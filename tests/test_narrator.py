from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.config import GovConfig, NarratorConfig, save_config
from didsemver.adapters.git.release import generate_changelog, generate_release_notes
from didsemver.application.generator import add_feature, scaffold_governance
from didsemver.domain.compiler import compile_and_bump, resolve_version
from didsemver.domain.models import DidSemVer, Stage
from didsemver.domain.narrator import narrate_version
from didsemver.entrypoints.mcp.server import _handle_tool_call


class TestNarrator(unittest.TestCase):
    def test_standalone_vector_en_and_id(self) -> None:
        vec = (
            "0x05-PRD.1-1.1.1.1.0+feat@"
            "[K1:NONE|K2:NONE|K3:TODO-02.1,TODO-03.1,TODO-01.1,TODO-04.1"
            "|TSK:feat/todo-esm-cdn|ISS:FEAT:TODO-001|GIT:48409b7]~1fde689c"
        )
        dv = DidSemVer.parse(vec)

        en_concise = dv.explain(lang="en", mode="concise")
        self.assertIn("v1.1.0", en_concise)
        self.assertIn("1fde689c", en_concise)
        self.assertIn("2 additional specifications", en_concise)

        en_narrative = dv.explain(lang="en", mode="narrative")
        self.assertIn("FEAT:TODO-001", en_narrative)
        self.assertIn("feat/todo-esm-cdn", en_narrative)
        self.assertIn("48409b7", en_narrative)
        self.assertIn("Meta-Kernel v1", en_narrative)

        id_narrative = dv.explain(lang="id", mode="narrative")
        self.assertIn("v1.1.0", id_narrative)
        self.assertIn("FEAT:TODO-001", id_narrative)
        self.assertIn("Merkle proof 1fde689c", id_narrative)

    def test_lexicon_override_and_malformed_resilience(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            scaffold_governance(root)
            add_feature(root, "FEAT_BILLING")

            # Custom .agent-gov/lexicon.yaml override
            ov = root / ".agent-gov" / "lexicon.yaml"
            ov.write_text(
                "en:\n  stages:\n    0x00-DRF:\n      - 'Custom Enterprise Draft Baseline'\n",
                encoding="utf-8",
            )
            snap = compile_and_bump(root, bump_override="MINOR")
            manifest = json.loads((root / ".agent-gov" / "MANIFEST.lock").read_text(encoding="utf-8"))
            self.assertIn("Custom Enterprise Draft Baseline", manifest["human_summary"])
            self.assertIn("FEAT_BILLING", manifest["human_summary"])

            # resolve_version returns human_summary + human_narrative
            res = resolve_version(root, snap.version.short_format())
            self.assertTrue(res["found"])
            self.assertIn("Custom Enterprise Draft Baseline", res["human_summary"])
            self.assertIn("Merkle proof", res["human_narrative"])

            # Inline custom_lexicon in GovConfig overrides file
            cfg = GovConfig(
                narrator=NarratorConfig(
                    custom_lexicon={"en": {"stages": {"0x00-DRF": ["Inline Override Draft"]}}}
                )
            )
            save_config(root, cfg)
            out_inline = narrate_version(snap.version, snap=snap, project_root=root, mode="concise")
            self.assertIn("Inline Override Draft", out_inline)

            # Malformed .agent-gov/lexicon.yaml does not crash
            ov.write_text(":::invalid_yaml:::[", encoding="utf-8")
            safe_out = narrate_version(snap.version, snap=snap, project_root=root, mode="concise")
            self.assertIn(snap.version.short_format(), safe_out)

            # Release notes, changelog, and MCP didsemver_narrate
            notes = generate_release_notes(root, write_file=True)
            self.assertIn("Inline Override Draft", notes)
            cl = generate_changelog(root, write_file=True)
            self.assertIn("Inline Override Draft", cl)

            mcp_res = _handle_tool_call("didsemver_narrate", {"lang": "id"}, root)
            self.assertIn("v" + snap.version.short_format(), mcp_res["concise"])
            self.assertIn("Merkle proof", mcp_res["narrative"])


if __name__ == "__main__":
    unittest.main()
