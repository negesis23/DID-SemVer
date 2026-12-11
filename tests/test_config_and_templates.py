from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.analysis.ast_analyzer import analyze_source_file, scan_secrets
from didsemver.adapters.analysis.lang_detector import is_source_code_file
from didsemver.adapters.config import (
    AnalysisConfig,
    BashPatternRule,
    GitConfig,
    GovConfig,
    SecretPatternRule,
    SecurityConfig,
    SwarmConfig,
    TelemetryConfig,
    load_config,
    save_config,
)
from didsemver.adapters.telemetry.ledger import list_memories, scrub_secrets, tail_telemetry
from didsemver.application.adopter.is_test_file import _is_test_file
from didsemver.application.generator import scaffold_governance
from didsemver.application.hooks.gatekeeper import evaluate_hook_gate
from didsemver.application.swarm.leases import acquire_lease, sweep_and_list_leases
from didsemver.application.swarm.orchestrator import run_isolated_subagent
from didsemver.application.swarm.watchdog import is_circuit_open, record_outcome
from didsemver.domain.conventional import validate_commit_message
from didsemver.entrypoints.mcp.server import _handle_tool_call
from didsemver.resources.template_renderer import get_jinja_env


class TestConfigAndTemplates(unittest.TestCase):
    def test_all_j2_templates_parse_cleanly(self) -> None:
        env = get_jinja_env()
        templates = [name for name in env.list_templates() if name.endswith(".j2")]
        self.assertGreaterEqual(len(templates), 25)
        for tpl_name in templates:
            tpl = env.get_template(tpl_name)
            self.assertIsNotNone(tpl)

    def test_gov_config_roundtrip_and_runtime_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            scaffold_governance(root)

            cfg = GovConfig(
                protected_gov_paths=[".agent-gov/MANIFEST.lock", ".agent-gov/CUSTOM_LOCK.json"],
                security=SecurityConfig(
                    extra_secret_patterns=[
                        SecretPatternRule(
                            name="Custom Vendor Key", pattern=r"VND_KEY_[A-Z0-9]{10}", scan=True, scrub=True,
                        ),
                    ],
                    extra_dangerous_bash_patterns=[
                        BashPatternRule(pattern=r"\bdropdb\b", description="Drop database blocked"),
                    ],
                ),
                swarm=SwarmConfig(
                    timeout_s=42,
                    lease_ttl_s=120,
                    watchdog_max_failures=2,
                    allowed_runners=["custom-runner"],
                ),
                analysis=AnalysisConfig(
                    verify_default_timeout_s=15,
                    max_debt_items=10,
                    extra_todo_markers=["TEMP_HACK", "WIP_FIX"],
                    extra_stub_markers=["PlaceholderError"],
                    extra_non_source_exts=[".custombin"],
                    test_dirs=["tests", "qa_suite"],
                ),
                git=GitConfig(
                    command_timeout_s=5,
                    log_limit=3,
                    commit_header_max_chars=25,
                    extra_conventional_types=["hotfix"],
                ),
                telemetry=TelemetryConfig(tail_limit=2, memory_list_limit=1),
            )
            save_config(root, cfg)
            loaded = load_config(root)

            self.assertEqual(loaded.swarm.timeout_s, 42)
            self.assertEqual(loaded.swarm.lease_ttl_s, 120)
            self.assertEqual(loaded.swarm.watchdog_max_failures, 2)
            self.assertEqual(loaded.swarm.allowed_runners, ["custom-runner"])
            self.assertEqual(loaded.analysis.verify_default_timeout_s, 15)
            self.assertEqual(loaded.git.log_limit, 3)
            self.assertEqual(loaded.telemetry.tail_limit, 2)
            self.assertEqual(loaded.telemetry.memory_list_limit, 1)

            # Custom protected_gov_paths enforced by hook gatekeeper
            ok, reason = evaluate_hook_gate(
                root,
                "PreToolUse",
                {"tool_name": "Write", "file_path": ".agent-gov/CUSTOM_LOCK.json"},
            )
            self.assertFalse(ok)
            self.assertIn("Security Veto", reason)

            # Custom extra_secret_patterns detected by scan_secrets, hook gate, and scrub_secrets
            findings = scan_secrets("token = 'VND_KEY_ABC1234567'", project_root=root)
            self.assertEqual(len(findings), 1)
            self.assertIn("Custom Vendor Key", findings[0].message)
            self.assertEqual(
                scrub_secrets("leak VND_KEY_ABC1234567 here", project_root=root),
                "leak [REDACTED_SECRET] here",
            )
            ok_sec, sec_reason = evaluate_hook_gate(
                root,
                "PreToolUse",
                {
                    "tool_name": "Write", "file_path": "src/a.py",
                    "tool_input": {"content": "K = 'VND_KEY_ABC1234567'"},
                },
            )
            self.assertFalse(ok_sec)
            self.assertIn("Custom Vendor Key", sec_reason)

            # Custom extra_dangerous_bash_patterns blocked by hook gate
            ok_bash, bash_reason = evaluate_hook_gate(
                root,
                "PreToolUse",
                {"tool_name": "Bash", "command": "dropdb prod"},
            )
            self.assertFalse(ok_bash)
            self.assertIn("Drop database blocked", bash_reason)

            # Custom extra_todo_markers & extra_stub_markers detected by analyze_source_file
            py_sample = root / "sample.py"
            py_sample.write_text(
                "def f():\n    # TEMP_HACK: fix later\n    raise PlaceholderError('x')\n", encoding="utf-8",
            )
            audit = analyze_source_file(py_sample, project_root=root)
            codes = {f.code for f in audit.findings}
            self.assertIn("IMPL_MARKER", codes)
            self.assertIn("IMPL_STUB", codes)

            # Custom extra_non_source_exts excluded by is_source_code_file
            bin_sample = root / "blob.custombin"
            bin_sample.write_text("def fake(): pass\n", encoding="utf-8")
            self.assertFalse(is_source_code_file(bin_sample, set(loaded.ignore_dirs), root))

            # Custom test_dirs honored by _is_test_file
            self.assertTrue(_is_test_file("qa_suite/check_auth.py", project_root=root))

            # Custom extra_conventional_types and commit_header_max_chars
            ok_cc, _ = validate_commit_message("hotfix(api): patch bug", project_root=root)
            self.assertTrue(ok_cc)
            ok_len, len_err = validate_commit_message(
                "hotfix(api): this summary is way longer than twenty five characters", project_root=root,
            )
            self.assertFalse(ok_len)
            self.assertIn("25", len_err)

            # Custom allowed_runners enforced by run_isolated_subagent
            with self.assertRaises(ValueError):
                run_isolated_subagent(root, "FEAT_CORE", runner_cmd="claude --help")

            # Custom lease_ttl_s applied when ttl_s is omitted
            ok_lease, _ = acquire_lease(root, "src/app.py", "sess-1")
            self.assertTrue(ok_lease)
            leases = sweep_and_list_leases(root)
            self.assertEqual(len(leases), 1)
            self.assertAlmostEqual(leases[0]["expires_at"] - leases[0]["acquired_at"], 120.0, delta=2.0)

            # Custom watchdog_max_failures=2 trips circuit breaker on 2nd failure
            tripped1, _ = record_outcome(root, "FEAT_CORE", "verifier", "FAILED", "boom")
            self.assertFalse(tripped1)
            tripped2, _ = record_outcome(root, "FEAT_CORE", "verifier", "FAILED", "boom")
            self.assertTrue(tripped2)
            is_open, _ = is_circuit_open(root, "FEAT_CORE", "verifier")
            self.assertTrue(is_open)

            # Custom telemetry tail_limit and memory_list_limit
            ledger = root / ".agent-gov" / "TELEMETRY_LEDGER.jsonl"
            ledger.write_text("\n".join(json.dumps({"i": i}) for i in range(5)) + "\n", encoding="utf-8")
            self.assertEqual(len(tail_telemetry(root)), 2)

            vdir = root / ".agent-gov" / "MEMORY_VAULT"
            vdir.mkdir(parents=True, exist_ok=True)
            for i in range(3):
                (vdir / f"MEM-00{i}.json").write_text(json.dumps({"id": i}), encoding="utf-8")
            self.assertEqual(len(list_memories(root)), 1)


    def test_mcp_promote_pipeline_uses_stage_order_and_config_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            scaffold_governance(root)
            cfg = GovConfig(
                swarm=SwarmConfig(lease_ttl_s=90),
                telemetry=TelemetryConfig(tail_limit=1),
            )
            save_config(root, cfg)

            # Should use Stage.order (not Stage.rank) without raising AttributeError
            res = _handle_tool_call("didsemver_promote_pipeline", {"target_stage": "0x01-PRT"}, root)
            self.assertIn("steps", res)

            # Should use GovConfig.swarm.lease_ttl_s when ttl_s is omitted
            lease_res = _handle_tool_call(
                "didsemver_lease", {"action": "acquire", "file_path": "src/x.py", "session_id": "s1"}, root,
            )
            self.assertTrue(lease_res["ok"])

            # Should use GovConfig.telemetry.tail_limit when limit is omitted
            tail_res = _handle_tool_call("didsemver_telemetry_tail", {}, root)
            self.assertLessEqual(len(tail_res["events"]), 1)


if __name__ == "__main__":
    unittest.main()
