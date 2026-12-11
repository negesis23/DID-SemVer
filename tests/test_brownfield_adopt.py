"""Strict integration tests for the Brownfield Adoption Engine (CLI, MCP, Subagent & Gates)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.config import GovConfig
from didsemver.adapters.plugins.ecosystem import install_plugin_ecosystem
from didsemver.adapters.security.hasher import compute_source_merkle
from didsemver.application.adopter import adopt_project, discover_codebase
from didsemver.domain.compiler import validate_governance
from didsemver.domain.models import Stage
from didsemver.entrypoints.mcp.server import TOOLS, _handle_tool_call


def _make_brownfield_repo(root: Path) -> None:
    (root / "src" / "auth").mkdir(parents=True)
    (root / "src" / "billing").mkdir(parents=True)
    (root / "tests").mkdir(parents=True)

    (root / "pyproject.toml").write_text(
        '[project]\nname = "legacy-app"\ndependencies = ["fastapi", "pytest"]\n',
        encoding="utf-8",
    )
    (root / "src" / "auth" / "service.py").write_text(
        '"""Authentication service."""\n\n\n'
        "class AuthService:\n"
        "    def verify_token(self, token: str) -> bool:\n"
        "        # TODO: migrate to JWT rotation\n"
        "        return bool(token and len(token) > 4)\n",
        encoding="utf-8",
    )
    (root / "src" / "billing" / "invoice.py").write_text(
        '"""Billing invoice service."""\n\n\n'
        "def calculate_total(amount: int, tax_rate: float) -> float:\n"
        "    return round(amount * (1.0 + tax_rate), 2)\n",
        encoding="utf-8",
    )
    (root / "tests" / "test_auth.py").write_text(
        "from src.auth.service import AuthService\n\n\n"
        "def test_verify_token():\n"
        "    svc = AuthService()\n"
        "    assert svc.verify_token('valid-token')\n",
        encoding="utf-8",
    )
    (root / "tests" / "test_billing.py").write_text(
        "from src.billing.invoice import calculate_total\n\n\n"
        "def test_calculate_total():\n"
        "    assert calculate_total(100, 0.1) == 110.0\n",
        encoding="utf-8",
    )


class TestBrownfieldAdopt(unittest.TestCase):
    def test_discovery_and_dry_run_are_non_destructive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_brownfield_repo(root)

            disc = discover_codebase(root)
            self.assertEqual(disc["detected_profile"], "web-api")
            self.assertEqual(disc["detected_verify_cmd"], "pytest -q")
            feats = {d["feature"]: d for d in disc["domains"]}
            self.assertIn("FEAT_AUTH", feats)
            self.assertIn("FEAT_BILLING", feats)
            self.assertIn("AuthService", feats["FEAT_AUTH"]["symbols"])
            self.assertIn("calculate_total", feats["FEAT_BILLING"]["symbols"])
            self.assertGreaterEqual(disc["legacy_debt_count"], 1)

            dry = adopt_project(root, dry_run=True)
            self.assertTrue(dry["ok"])
            self.assertTrue(dry["dry_run"])
            self.assertFalse((root / ".agent-gov").exists())

    def test_full_adopt_with_subagents_and_stage_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_brownfield_repo(root)

            res = adopt_project(root, use_subagents=True)
            self.assertTrue(res["ok"], res.get("gatekeeper_reason"))
            self.assertEqual(res["profile"], "web-api")
            self.assertIn("FEAT_AUTH", res["adopted_features"])
            self.assertIn("FEAT_BILLING", res["adopted_features"])
            self.assertEqual(res["receipts_count"], 6)  # 2 domains x 3 roles

            self.assertTrue((root / ".agent-gov" / "LEGACY_DEBT.md").is_file())
            self.assertTrue(list((root / ".agent-gov" / "02_ARCH_INVARIANTS" / "ADR").glob("ADR-001-*.md")))
            receipts_dir = root / ".agent-gov" / "SUBAGENT_RECEIPTS" / "ADOPT"
            self.assertEqual(len(list(receipts_dir.glob("*.json"))), 6)

            snap_drf = validate_governance(root, target_stage=Stage.DRF)
            self.assertTrue(snap_drf.gatekeeper_passed, [v.model_dump() for v in snap_drf.violations])
            snap_prt = validate_governance(root, target_stage=Stage.PRT)
            adopted_codes = [
                v.code for v in snap_prt.violations
                if v.rule_id and (v.rule_id.startswith("AUTH") or v.rule_id.startswith("BILL"))
            ]
            self.assertNotIn("IMPL_UNBOUND", adopted_codes)
            self.assertNotIn("SYMBOL_MISSING", adopted_codes)
            self.assertNotIn("MISSING_TEST_FILE", adopted_codes)

    def test_cli_mcp_and_plugin_integration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_brownfield_repo(root)

            proc = subprocess.run(
                [sys.executable, "-m", "didsemver", "adopt", "--root", str(root), "--dry-run", "--json"],
                capture_output=True,
                text=True,
                check=False,
                env={
                    **__import__("os").environ,
                    "PYTHONPATH": str(Path(__file__).resolve().parent.parent / "src"),
                },
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertTrue(payload["dry_run"])
            self.assertEqual(payload["profile"], "web-api")

            tool_names = {t["name"] for t in TOOLS}
            self.assertIn("didsemver_adopt", tool_names)
            mcp_res = _handle_tool_call("didsemver_adopt", {"root": str(root), "use_subagents": True}, root)
            self.assertTrue(mcp_res["ok"], mcp_res.get("gatekeeper_reason"))
            self.assertGreaterEqual(mcp_res["receipts_count"], 3)

            installed = install_plugin_ecosystem(root, target="all")
            self.assertTrue(any("didsemver-brownfield-adopter" in p for p in installed))
            self.assertTrue((root / ".claude" / "agents" / "didsemver-brownfield-adopter.md").is_file())

    def test_universal_exotic_unknown_and_binary_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # 1. Exotic language not in old allowlist (Zig) + build.zig
            (root / "build.zig").write_text(
                'const std = @import("std");\npub fn build(b: *std.Build) void {}\n',
                encoding="utf-8",
            )
            (root / "src" / "engine").mkdir(parents=True)
            (root / "src" / "engine" / "core.zig").write_text(
                "pub fn computeTick(delta: f64) f64 {\n    return delta * 2.0;\n}\n",
                encoding="utf-8",
            )
            # 2. Completely unknown custom language (.zlang) with TODO marker
            (root / "src" / "customdsl").mkdir(parents=True)
            dsl = root / "src" / "customdsl" / "rules.zlang"
            dsl.write_text(
                "module LedgerEngine {\n"
                "  // TODO: optimize custom rule compiler\n"
                "  fn evaluate_rule(input) {\n"
                "    return input;\n"
                "  }\n"
                "}\n",
                encoding="utf-8",
            )
            (root / "tests" / "customdsl").mkdir(parents=True)
            (root / "tests" / "customdsl" / "rules_test.zlang").write_text(
                "fn test_evaluate_rule() {\n  assert(evaluate_rule(1) == 1);\n}\n",
                encoding="utf-8",
            )
            # 3. Binary file (must be ignored safely)
            (root / "assets").mkdir(parents=True)
            (root / "assets" / "logo.bin").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")

            disc = discover_codebase(root)
            self.assertEqual(disc["detected_verify_cmd"], "zig build test")
            feats = {d["feature"]: d for d in disc["domains"]}
            self.assertIn("FEAT_ENGINE", feats)
            self.assertIn("FEAT_CUSTOMDSL", feats)
            self.assertIn("computeTick", feats["FEAT_ENGINE"]["symbols"])
            self.assertIn("LedgerEngine", feats["FEAT_CUSTOMDSL"]["symbols"])
            self.assertIn("evaluate_rule", feats["FEAT_CUSTOMDSL"]["symbols"])
            self.assertIn("unknown(.zlang)", feats["FEAT_CUSTOMDSL"]["languages"])
            self.assertGreaterEqual(disc["legacy_debt_count"], 1)

            cfg = GovConfig()
            m1 = compute_source_merkle(root, cfg)
            dsl.write_text(
                dsl.read_text(encoding="utf-8") + "fn extra_fn(x) { return x; }\n", encoding="utf-8",
            )
            m2 = compute_source_merkle(root, cfg)
            self.assertNotEqual(m1, m2)

            res = adopt_project(root, use_subagents=False)
            self.assertTrue(res["ok"], res.get("gatekeeper_reason"))


if __name__ == "__main__":
    unittest.main()
