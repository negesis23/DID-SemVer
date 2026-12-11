"""Strict tests for Multi-Session File Leases, Swarm Watchdog, Learner, and Lean Index."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.application.generator import add_feature, scaffold_governance
from didsemver.application.hooks.gatekeeper import evaluate_hook_gate
from didsemver.application.learner import learn_invariant
from didsemver.application.swarm.leases import acquire_lease, release_lease, sweep_and_list_leases
from didsemver.application.swarm.orchestrator import run_isolated_subagent
from didsemver.application.swarm.watchdog import is_circuit_open, reset_watchdog
from didsemver.domain.compiler import compile_and_bump
from didsemver.entrypoints.mcp.server import _handle_tool_call


class TestLeasesWatchdogLearner(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        os.environ["DIDSEMVER_KEY_DIR"] = str(self.root / ".ext_keys")
        scaffold_governance(self.root, profile="generic")
        add_feature(self.root, "CORE")
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src" / "app.py").write_text("def ok():\n    return 42\n", encoding="utf-8")
        compile_and_bump(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_multi_session_file_lease_and_stale_lock_autosweep(self) -> None:
        ok_a, msg_a = evaluate_hook_gate(
            self.root,
            "PreToolUse",
            {"tool_name": "Edit", "session_id": "sess-A", "tool_input": {"file_path": "src/app.py"}},
        )
        self.assertTrue(ok_a, msg_a)

        ok_b, msg_b = evaluate_hook_gate(
            self.root,
            "PreToolUse",
            {"tool_name": "Edit", "session_id": "sess-B", "tool_input": {"file_path": "src/app.py"}},
        )
        self.assertFalse(ok_b)
        self.assertIn("Concurrency Veto", msg_b)

        self.assertTrue(release_lease(self.root, "src/app.py", "sess-A"))
        ok_b2, _ = acquire_lease(self.root, "src/app.py", "sess-B")
        self.assertTrue(ok_b2)

        leases_file = self.root / ".agent-gov" / "FILE_LEASES.json"
        leases_file.write_text(
            json.dumps(
                {
                    "src/expired.py": {
                        "session_id": "old-ttl", "pid": None, "acquired_at": 1.0,
                        "expires_at": time.time() - 5,
                    },
                    "src/deadpid.py": {
                        "session_id": "dead-proc", "pid": 999999, "acquired_at": 1.0,
                        "expires_at": time.time() + 600,
                    },
                    "src/alive.py": {
                        "session_id": "alive-sess", "pid": None, "acquired_at": time.time(),
                        "expires_at": time.time() + 600,
                    },
                }
            ),
            encoding="utf-8",
        )
        active = sweep_and_list_leases(self.root)
        self.assertEqual([item["file"] for item in active], ["src/alive.py"])

        ok_t1, _ = evaluate_hook_gate(
            self.root, "PreToolUse",
            {"tool_name": "Write", "tool_input": {"file_path": ".agent-gov/FILE_LEASES.json"}},
        )
        ok_t2, _ = evaluate_hook_gate(
            self.root, "PreToolUse",
            {"tool_name": "Write", "tool_input": {"file_path": ".agent-gov/WATCHDOG_STATE.json"}},
        )
        self.assertFalse(ok_t1)
        self.assertFalse(ok_t2)

    def test_watchdog_circuit_breaker_and_timeout(self) -> None:
        fail_proc = SimpleNamespace(returncode=1, stdout="", stderr="identical_error")
        with patch("subprocess.run", return_value=fail_proc) as mocked_run:
            for i in range(3):
                rec = run_isolated_subagent(
                    self.root, "FEAT_CORE", role="verifier", runner_cmd="claude -p verify",
                )
                self.assertEqual(
                    rec.status, "FAILED",
                    f"Run {i + 1} should be FAILED, got {rec.status}: {rec.output_summary}",
                )
            self.assertEqual(mocked_run.call_count, 3)

            opened, reason = is_circuit_open(self.root, "FEAT_CORE", "verifier")
            self.assertTrue(opened, reason)

            # 4th run short-circuits immediately without invoking subprocess.run
            rec4 = run_isolated_subagent(
                self.root, "FEAT_CORE", role="verifier", runner_cmd="claude -p verify",
            )
            self.assertEqual(rec4.status, "CIRCUIT_OPEN")
            self.assertEqual(mocked_run.call_count, 3)

        cleared = reset_watchdog(self.root, "FEAT_CORE")
        self.assertEqual(cleared, 1)
        opened_after, _ = is_circuit_open(self.root, "FEAT_CORE", "verifier")
        self.assertFalse(opened_after)

        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("claude", 1)):
            rec_to = run_isolated_subagent(
                self.root,
                "FEAT_CORE",
                role="feature-implementer",
                runner_cmd="claude -p slow",
                timeout_s=1,
            )
            self.assertEqual(rec_to.status, "TIMEOUT")

    def test_failure_to_invariant_learner_and_lean_index(self) -> None:
        inv_path = learn_invariant(
            self.root,
            rule_id="LRN-10",
            title="Forbid blocking sleep",
            pattern=r"time\.sleep\(",
            message="Use async sleep instead of blocking time.sleep",
        )
        self.assertTrue(inv_path.exists())

        snap = scan_governance(self.root)
        self.assertIn("LRN-10", snap.rules)

        ok, reason = evaluate_hook_gate(
            self.root,
            "PreToolUse",
            {
                "tool_name": "Write",
                "tool_input": {"file_path": "src/worker.py", "content": "import time\ntime.sleep(5)\n"},
            },
        )
        self.assertFalse(ok)
        self.assertIn("LRN-10", reason)

        ok_pc, _ = evaluate_hook_gate(self.root, "PreCompact", {"message": "compact"})
        self.assertTrue(ok_pc)
        idx_file = self.root / ".agent-gov" / "LEAN_INDEX.md"
        self.assertTrue(idx_file.exists())
        idx_text = idx_file.read_text(encoding="utf-8")
        self.assertIn("DID-SemVer Lean Anchor Index", idx_text)
        self.assertLess(len(idx_text.split()), 400)

    def test_mcp_and_cli_for_new_resilience_commands(self) -> None:
        res_acq = _handle_tool_call(
            "didsemver_lease", {"action": "acquire", "file_path": "src/app.py", "session_id": "mcp-1"},
            self.root,
        )
        self.assertTrue(res_acq["ok"])
        res_lst = _handle_tool_call("didsemver_lease", {"action": "list"}, self.root)
        self.assertEqual(len(res_lst["leases"]), 1)
        res_rel = _handle_tool_call(
            "didsemver_lease", {"action": "release", "file_path": "src/app.py", "session_id": "mcp-1"},
            self.root,
        )
        self.assertTrue(res_rel["released"])

        res_lrn = _handle_tool_call(
            "didsemver_learn_invariant",
            {
                "rule_id": "LRN-99", "title": "No print debug", "pattern": r"\bprint\(",
                "message": "Use structured logger",
            },
            self.root,
        )
        self.assertIn("LEARNED_INVARIANTS.md", res_lrn["learned_file"])

        p_idx = subprocess.run(
            [sys.executable, "-m", "didsemver", "index", "--root", str(self.root)], capture_output=True,
            text=True, check=True,
        )
        self.assertIn("LEAN_INDEX.md", p_idx.stdout)
        p_wd = subprocess.run(
            [sys.executable, "-m", "didsemver", "watchdog", "reset", "--root", str(self.root)],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("cleared", p_wd.stdout)


if __name__ == "__main__":
    unittest.main()
