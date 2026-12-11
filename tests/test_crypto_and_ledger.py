"""Ed25519 Manifest/Receipt Tamper Detection, Hash-Chained Ledger & Dual-Layer SemVer Tests."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from didsemver.domain.compiler import compile_and_bump, resolve_version
from didsemver.application.generator import scaffold_governance
from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.telemetry.ledger import verify_chain


class TestCryptoAndLedger(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="did_crypto_"))
        os.environ["DIDSEMVER_KEY_DIR"] = str(self.tmp / ".ext_keys")
        scaffold_governance(self.tmp, profile="cli")
        self.snap = compile_and_bump(self.tmp)

    def tearDown(self) -> None:
        os.environ.pop("DIDSEMVER_KEY_DIR", None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_dual_layer_resolve_short_and_digest(self) -> None:
        short_v = self.snap.version.short_format()
        digest = self.snap.version.gov_digest()
        r1 = resolve_version(self.tmp, short_v)
        r2 = resolve_version(self.tmp, digest)
        self.assertTrue(r1["found"])
        self.assertEqual(r1["vector"], self.snap.version.format())
        self.assertTrue(r2["found"])
        self.assertEqual(r2["short_version"], short_v)

    def test_manifest_tamper_detected_by_ed25519(self) -> None:
        mp = self.tmp / ".agent-gov/MANIFEST.lock"
        data = json.loads(mp.read_text(encoding="utf-8"))
        data["short_version"] = "9.9.9-prod.forged"
        mp.write_text(json.dumps(data, indent=2), encoding="utf-8")

        snap = scan_governance(self.tmp)
        self.assertEqual(snap.manifest_state, "tampered")
        self.assertFalse(snap.gatekeeper_passed)
        self.assertIn("MANIFEST_TAMPERED", {v.code for v in snap.violations})

    def test_ledger_tamper_detected_by_hash_chain(self) -> None:
        compile_and_bump(self.tmp)
        lp = self.tmp / ".agent-gov/LEDGER.jsonl"
        lines = lp.read_text(encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(lines), 2)
        obj = json.loads(lines[0])
        obj["stage"] = "0x05-PRD"
        lines[0] = json.dumps(obj)
        lp.write_text("\n".join(lines) + "\n", encoding="utf-8")

        probs = verify_chain(self.tmp)
        self.assertTrue(len(probs) >= 1)
        snap = scan_governance(self.tmp)
        self.assertFalse(snap.gatekeeper_passed)
        self.assertIn("LEDGER_BROKEN", {v.code for v in snap.violations})


if __name__ == "__main__":
    unittest.main()
