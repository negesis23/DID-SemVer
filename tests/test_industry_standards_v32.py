"""Strict tests for 2026 Industry Standards:

llms.txt, EARS, Scoped Rules, DESIGN.md, TASKS.md, ADR & agent.json.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.plugins.ecosystem import install_plugin_ecosystem
from didsemver.application.doc_generator import generate_all_docs
from didsemver.application.generator import add_adr, add_feature, scaffold_governance
from didsemver.application.hooks.gatekeeper import evaluate_hook_gate
from didsemver.domain.compiler import compile_and_bump, validate_governance
from didsemver.domain.models import Stage
from didsemver.entrypoints.mcp.server import _handle_tool_call


class TestIndustryStandardsV32(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        os.environ["DIDSEMVER_KEY_DIR"] = str(self.root / ".ext_keys")

    def tearDown(self) -> None:
        os.environ.pop("DIDSEMVER_KEY_DIR", None)
        self.tmp.cleanup()

    def test_frontend_profile_design_tokens_scoped_rules_and_cursor_mdc(self) -> None:
        scaffold_governance(self.root, profile="frontend")
        compile_and_bump(self.root)

        feat_dir = self.root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / "FEAT_CORE"
        self.assertTrue((feat_dir / "DESIGN.md").is_file())
        self.assertTrue((feat_dir / "TASKS.md").is_file())
        self.assertTrue((self.root / ".agent-gov" / "02_ARCH_INVARIANTS" / "INV_DESIGN_TOKENS.md").is_file())

        # Scoped rule DSN-01.1 blocks raw hex in src/Button.css but allows src/tokens.css
        ok_bad, msg_bad = evaluate_hook_gate(
            self.root,
            "PreToolUse",
            {
                "tool_name": "Write",
                "tool_input": {"file_path": "src/Button.css", "content": ".btn { color: #ff00aa; }\n"},
            },
        )
        ok_tok, msg_tok = evaluate_hook_gate(
            self.root,
            "PreToolUse",
            {
                "tool_name": "Write",
                "tool_input": {"file_path": "src/tokens.css", "content": ":root { --primary: #ff00aa; }\n"},
            },
        )
        ok_py, msg_py = evaluate_hook_gate(
            self.root,
            "PreToolUse",
            {
                "tool_name": "Write",
                "tool_input": {"file_path": "src/server.py", "content": "COLOR = '#ff00aa'\n"},
            },
        )
        self.assertFalse(ok_bad)
        self.assertIn("DSN-01.1", msg_bad)
        self.assertTrue(ok_tok, msg_tok)
        self.assertTrue(ok_py, msg_py)

        # Exported .cursor/rules/didsemver-dsn-01.1.mdc has globs frontmatter
        install_plugin_ecosystem(self.root, target="cursor")
        mdc = self.root / ".cursor" / "rules" / "didsemver-dsn-01.1.mdc"
        self.assertTrue(mdc.is_file())
        self.assertIn("globs:", mdc.read_text(encoding="utf-8"))

    def test_fullstack_profile_and_ears_validation(self) -> None:
        scaffold_governance(self.root, profile="fullstack")
        snap = validate_governance(self.root)
        self.assertTrue(snap.gatekeeper_passed, snap.violations)

        # Invalid EARS statement triggers EARS_SYNTAX_INVALID
        spec_p = self.root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / "FEAT_CORE" / "SPECS.md"
        spec_p.write_text(
            spec_p.read_text(encoding="utf-8").replace(
                (
                    'WHEN FEAT_CORE receives a valid request '
                    'THEN THE SYSTEM SHALL execute deterministically and return a typed result'
                ),
                'Just do the thing somehow',
            ),
            encoding="utf-8",
        )
        snap_bad = validate_governance(self.root, target_stage=Stage.DRF)
        self.assertFalse(snap_bad.gatekeeper_passed)
        self.assertTrue(any(v.code == "EARS_SYNTAX_INVALID" for v in snap_bad.violations))

    def test_adr_llms_txt_and_agent_card_generation(self) -> None:
        scaffold_governance(self.root, profile="generic")
        res_adr = add_adr(self.root, "Use Ed25519 Signatures", decision="Sign MANIFEST.lock with Ed25519")
        self.assertEqual(res_adr["adr_id"], "ADR-001")
        self.assertTrue(Path(res_adr["file"]).is_file())

        # MCP add_adr increments to ADR-002
        res_adr2 = _handle_tool_call("didsemver_add_adr", {"title": "Require Isolated Worktrees"}, self.root)
        self.assertEqual(res_adr2["adr_id"], "ADR-002")

        # Feature depending on ADR-001 passes DRF without REF_DANGLING
        add_feature(self.root, "AUTH")
        sp = self.root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / "FEAT_AUTH" / "SPECS.md"
        sp.write_text(
            sp.read_text(encoding="utf-8").replace("depends: []", "depends: [ADR-001]"), encoding="utf-8",
        )
        snap = compile_and_bump(self.root)
        self.assertTrue(snap.gatekeeper_passed, snap.violations)

        # .well-known/agent.json created by compile_and_bump
        card_p = self.root / ".well-known" / "agent.json"
        self.assertTrue(card_p.is_file())
        card = json.loads(card_p.read_text(encoding="utf-8"))
        self.assertEqual(card["short_version"], snap.version.short_format())
        self.assertTrue(card["ed25519_public_key_sha256"])
        self.assertIn("didsemver_add_adr", card["mcp_tools"])

        # llms.txt & llms-full.txt generated by docs
        generate_all_docs(self.root)
        llms = (self.root / "llms.txt").read_text(encoding="utf-8")
        llms_full = (self.root / "llms-full.txt").read_text(encoding="utf-8")
        self.assertIn("FEAT_AUTH", llms)
        self.assertIn("ADR-001", llms)
        self.assertIn("Use Ed25519 Signatures", llms_full)

        # CLI add-adr works
        p_cli = subprocess.run(
            [sys.executable, "-m", "didsemver", "add-adr", "Adopt OpenAPI 3.1", "--root", str(self.root)],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("ADR-003", p_cli.stdout)


if __name__ == "__main__":
    unittest.main()
