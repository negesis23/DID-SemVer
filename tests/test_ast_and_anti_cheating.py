"""Strict AST, Pygments Multi-Language, Anti-Cheating & Stage-Gate Tests."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.application.generator import add_feature, scaffold_governance
from didsemver.application.swarm.orchestrator import run_consensus_swarm
from didsemver.domain.compiler import compile_and_bump
from didsemver.domain.models import Stage


class TestAstAndStageGates(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="did_ast_"))
        self.key_dir = self.tmp / ".ext_keys"
        os.environ["DIDSEMVER_KEY_DIR"] = str(self.key_dir)
        scaffold_governance(self.tmp, profile="generic")
        compile_and_bump(self.tmp)

    def tearDown(self) -> None:
        os.environ.pop("DIDSEMVER_KEY_DIR", None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_billing_spec(self, verify_cmd: str = "", checked: bool = False) -> None:
        add_feature(self.tmp, "BILLING")
        chk = "x" if checked else " "
        spec = self.tmp / ".agent-gov/03_DOMAIN_TOPOLOGY/FEAT_BILLING/SPECS.md"
        spec.write_text(
            f"""---
module: FEAT_BILLING_SPECS
version_weight: MINOR
enforcement_stage: 0x01-PRT
semantic_label: feat
---

# FEAT_BILLING — Functional Specification

## [RULE: BILL-01.1] Idempotent Charge
```yaml didsemver
target: "FEAT_BILLING charge"
branch: "feat/billing-charge"
issue: "BUG-CRITICAL:BILL-001"
depends: [SEC-01.1, SEC-02.1]
impl:
  files: [src/billing.py]
  tests: [tests/test_billing.py]
  symbols: [BillingService, BillingService.charge, test_charge_ok]
verify:
  cmd: "{verify_cmd}"
```

- [{chk}] Bound and verified
""",
            encoding="utf-8",
        )

    def test_missing_impl_files_blocks_prt(self) -> None:
        self._write_billing_spec()
        snap = scan_governance(self.tmp, target_stage=Stage.PRT)
        self.assertFalse(snap.gatekeeper_passed)
        codes = {v.code for v in snap.violations}
        self.assertIn("IMPL_MISSING", codes)

    def test_stub_function_and_todo_blocked_by_ast(self) -> None:
        self._write_billing_spec()
        (self.tmp / "src").mkdir()
        (self.tmp / "tests").mkdir()
        (self.tmp / "src/billing.py").write_text(
            "class BillingService:\n    def charge(self, amt: int) -> int:\n        # TODO: "
            "implement\n        pass\n",
            encoding="utf-8",
        )
        (self.tmp / "tests/test_billing.py").write_text(
            "def test_charge_ok():\n    assert True\n",
            encoding="utf-8",
        )
        snap = scan_governance(self.tmp, target_stage=Stage.ALP)
        codes = {v.code for v in snap.violations}
        self.assertIn("IMPL_STUB", codes)
        self.assertIn("IMPL_MARKER", codes)
        self.assertIn("TEST_TAUTOLOGY", codes)
        self.assertIn("TEST_NO_ASSERTIONS", codes)

    def test_forbid_call_and_pygments_comment_immunity(self) -> None:
        self._write_billing_spec()
        (self.tmp / "src").mkdir()
        (self.tmp / "tests").mkdir()
        # Python file with forbidden eval()
        (self.tmp / "src/billing.py").write_text(
            "class BillingService:\n    def charge(self, amt: int) -> int:\n        return eval('amt + 1')\n",
            encoding="utf-8",
        )
        (self.tmp / "tests/test_billing.py").write_text(
            "def test_charge_ok():\n    assert 2 + 2 == 4\n",
            encoding="utf-8",
        )
        snap = scan_governance(self.tmp, target_stage=Stage.ALP)
        self.assertIn("INV_FORBID", {v.code for v in snap.violations})

        # Now test Pygments comment immunity on TypeScript (remove previous py file)
        (self.tmp / "src/billing.py").unlink()
        spec = self.tmp / ".agent-gov/03_DOMAIN_TOPOLOGY/FEAT_BILLING/SPECS.md"
        txt = spec.read_text(encoding="utf-8").replace("src/billing.py", "src/billing.ts")
        spec.write_text(txt, encoding="utf-8")
        (self.tmp / "src/billing.ts").write_text(
            "// eval('this is just a comment')\nexport class BillingService {\n  charge(amt: "
            "number): number { return amt * 2; }\n}\n",
            encoding="utf-8",
        )
        snap_ts = scan_governance(self.tmp, target_stage=Stage.ALP)
        forbid_viols = [v for v in snap_ts.violations if v.code == "INV_FORBID"]
        self.assertEqual(forbid_viols, [])

    def test_full_promotion_drf_to_rcd_with_real_evidence(self) -> None:
        self._write_billing_spec(verify_cmd="python3 -m unittest discover -s tests -q", checked=True)
        # Also satisfy CORE rule so global gate passes
        core_spec = self.tmp / ".agent-gov/03_DOMAIN_TOPOLOGY/FEAT_CORE/SPECS.md"
        core_spec.write_text(
            core_spec.read_text(encoding="utf-8")
            .replace("files: []", "files: [src/billing.py]")
            .replace("tests: []", "tests: [tests/test_billing.py]")
            .replace("symbols: []", "symbols: [BillingService]")
            .replace('cmd: ""', 'cmd: "python3 -m unittest discover -s tests -q"')
            .replace("- [ ]", "- [x]"),
            encoding="utf-8",
        )
        (self.tmp / "src").mkdir()
        (self.tmp / "tests").mkdir()
        (self.tmp / "src/billing.py").write_text(
            "class BillingService:\n    def charge(self, amt: int) -> int:\n        return amt + 100\n",
            encoding="utf-8",
        )
        (self.tmp / "tests/test_billing.py").write_text(
            "import unittest\nfrom src.billing import BillingService\nclass "
            "TestBill(unittest.TestCase):\n    def test_charge_ok(self):\n        "
            "self.assertEqual(BillingService().charge(50), 150)\n",
            encoding="utf-8",
        )
        # Promote to 0x03-BET (runs unittest!)
        snap_bet = compile_and_bump(self.tmp, promote_stage=Stage.BET)
        self.assertTrue(snap_bet.gatekeeper_passed, snap_bet.violations)
        self.assertEqual(snap_bet.version.stage, Stage.BET)
        self.assertTrue(len(snap_bet.evidence) >= 1)
        self.assertEqual(snap_bet.evidence[0].exit_code, 0)

        # Run 3-role swarm to get Ed25519-signed consensus receipts
        sw = run_consensus_swarm(self.tmp, use_worktree=False)
        self.assertEqual(sw["blocked_features"], [])
        snap_rcd = compile_and_bump(self.tmp, promote_stage=Stage.RCD)
        self.assertTrue(snap_rcd.gatekeeper_passed, snap_rcd.violations)
        self.assertEqual(snap_rcd.version.stage, Stage.RCD)


if __name__ == "__main__":
    unittest.main()
