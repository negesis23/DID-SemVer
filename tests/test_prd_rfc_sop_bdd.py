"""Strict tests for PRD, RFC, SOP/Runbook, and BDD/Gherkin .feature validation."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.analysis.ast_analyzer import analyze_source_file
from didsemver.application.generator import add_feature, add_prd, add_rfc, add_sop, scaffold_governance
from didsemver.domain.compiler import compile_and_bump, validate_governance
from didsemver.entrypoints.mcp.server import _handle_tool_call


class TestPrdRfcSopBdd(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        os.environ["DIDSEMVER_KEY_DIR"] = str(self.root / ".ext_keys")
        scaffold_governance(self.root, profile="generic")
        compile_and_bump(self.root)

    def tearDown(self) -> None:
        os.environ.pop("DIDSEMVER_KEY_DIR", None)
        self.tmp.cleanup()

    def test_prd_rfc_sop_creation_scan_and_dependencies(self) -> None:
        p1 = add_prd(
            self.root, "Checkout Platform", problem="Slow checkout", users="Shoppers", feature_name="CORE",
        )
        self.assertEqual(p1["prd_id"], "PRD-CORE")
        self.assertTrue(Path(p1["file"]).is_file())

        r1 = add_rfc(self.root, "Async Event Bus", summary="Move billing to async queue", status="accepted")
        self.assertEqual(r1["rfc_id"], "RFC-001")
        self.assertTrue(Path(r1["file"]).is_file())

        s1 = add_sop(
            self.root, "Zero-Downtime Rollback", trigger="Error rate > 2%", rollback="git revert HEAD",
        )
        self.assertEqual(s1["sop_id"], "SOP-001")
        self.assertTrue(Path(s1["file"]).is_file())

        # Feature can reference PRD-CORE, RFC-001, and SOP-001 via depends
        add_feature(self.root, "BILLING")
        sp = self.root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / "FEAT_BILLING" / "SPECS.md"
        sp.write_text(
            sp.read_text(encoding="utf-8").replace("depends: []", "depends: [RFC-001, SOP-001]"),
            encoding="utf-8",
        )

        snap = validate_governance(self.root)
        self.assertTrue(snap.gatekeeper_passed, snap.violations)
        self.assertIn("PRD-CORE", snap.rules)
        self.assertIn("RFC-001", snap.rules)
        self.assertIn("SOP-001", snap.rules)

    def test_bdd_gherkin_feature_validation(self) -> None:
        feat_dir = self.root / "features"
        feat_dir.mkdir(exist_ok=True)
        good_feat = feat_dir / "login.feature"
        good_feat.write_text(
            "Feature: User Login\n"
            "  Scenario: Valid credentials\n"
            "    Given a registered user\n"
            "    When they submit valid credentials\n"
            "    Then they receive a session token\n",
            encoding="utf-8",
        )
        res_good = analyze_source_file(good_feat)
        self.assertEqual(res_good.language, "gherkin")
        self.assertEqual(res_good.findings, [])
        self.assertEqual(res_good.real_assertions, 1)
        self.assertIn("Valid credentials", res_good.symbols_found)

        bad_feat = feat_dir / "broken.feature"
        bad_feat.write_text("Just random text without Feature or Scenario\n", encoding="utf-8")
        res_bad = analyze_source_file(bad_feat)
        codes = {f.code for f in res_bad.findings}
        self.assertIn("IMPL_SYNTAX", codes)
        self.assertIn("IMPL_STUB", codes)

    def test_cli_and_mcp_for_prd_rfc_sop(self) -> None:
        m_prd = _handle_tool_call("didsemver_add_prd", {"title": "Global Search"}, self.root)
        self.assertEqual(m_prd["prd_id"], "PRD-01")
        m_rfc = _handle_tool_call("didsemver_add_rfc", {"title": "Vector Index"}, self.root)
        self.assertEqual(m_rfc["rfc_id"], "RFC-001")
        m_sop = _handle_tool_call("didsemver_add_sop", {"title": "Incident Triage"}, self.root)
        self.assertEqual(m_sop["sop_id"], "SOP-001")

        p_rfc = subprocess.run(
            [sys.executable, "-m", "didsemver", "add-rfc", "CLI RFC", "--root", str(self.root)],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("RFC-002", p_rfc.stdout)
        p_sop = subprocess.run(
            [sys.executable, "-m", "didsemver", "add-sop", "CLI SOP", "--root", str(self.root)],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("SOP-002", p_sop.stdout)


if __name__ == "__main__":
    unittest.main()
