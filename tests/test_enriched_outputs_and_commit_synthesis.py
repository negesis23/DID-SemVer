import subprocess
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.git.ops import git_commit_governed
from didsemver.adapters.git.release import (
    generate_changelog,
    generate_pr_and_release_templates,
    generate_release_notes,
)
from didsemver.adapters.plugins.agent_catalog.agent_catalog_constants import AGENT_SPECS
from didsemver.application.doc_generator import generate_all_docs
from didsemver.application.generator import add_feature, scaffold_governance
from didsemver.domain.compiler import compile_and_bump, get_remediation
from didsemver.domain.compiler.write_violations_report import _write_violations_report
from didsemver.domain.conventional import synthesize_commit_message
from didsemver.domain.models import GovernanceSnapshot, Severity, Violation
from didsemver.resources.template_renderer import render_template


class TestEnrichedOutputsAndCommitSynthesis(unittest.TestCase):
    def test_mcp_tool_count_and_narrate_in_catalog_and_template(self) -> None:
        orch = [spec for spec in AGENT_SPECS if spec[0] == "didsemver-orchestrator"][0]
        self.assertIn("30 MCP tools", orch[1])
        rendered = render_template("plugins/references/mcp-cli.md.j2", cli_str="didsemver")
        self.assertIn("30 Tools", rendered)
        self.assertIn("didsemver_narrate", rendered)

    def test_remediation_hints_and_violations_report(self) -> None:
        self.assertIn("doctor --reset-baseline", get_remediation("NO_CODE_DELTA", "FEAT_BILLING-01"))
        self.assertIn("swarm --worktree", get_remediation("CONSENSUS_MISSING"))
        with tempfile.TemporaryDirectory() as tmp:
            gov_dir = Path(tmp) / ".agent-gov"
            gov_dir.mkdir(parents=True, exist_ok=True)
            from didsemver.domain.models import DidSemVer

            snap = GovernanceSnapshot(
                root_dir=tmp,
                version=DidSemVer(),
                gatekeeper_passed=False,
                gatekeeper_reason="Blocked at 0x04-RCD",
                violations=[
                    Violation(
                        code="CONSENSUS_MISSING",
                        severity=Severity.BLOCKER,
                        rule_id="FEAT_CORE-01",
                        source_file=".agent-gov/03_DOMAIN_TOPOLOGY/FEAT_CORE/SPECS.md",
                        line_no=10,
                        message="Missing receipts",
                        gate="0x04-RCD",
                    )
                ],
            )
            _write_violations_report(gov_dir, snap)
            text = (gov_dir / "VIOLATIONS.md").read_text(encoding="utf-8")
            self.assertIn("**Remediation**:", text)
            self.assertIn("didsemver swarm --worktree", text)

    def test_enriched_docs_release_notes_changelog_pr_and_commit_synthesis(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init"], cwd=tmp, check=True, capture_output=True)
            subprocess.run(
                ["git", "config", "user.email", "test@example.com"], cwd=tmp, check=True, capture_output=True,
            )
            subprocess.run(["git", "config", "user.name", "Tester"], cwd=tmp, check=True, capture_output=True)

            scaffold_governance(root, profile="generic")
            (root / "src").mkdir(parents=True, exist_ok=True)
            (root / "tests").mkdir(parents=True, exist_ok=True)
            (root / "src" / "billing.py").write_text(
                "def charge(amount: int) -> int:\n    return amount\n",
                encoding="utf-8",
            )
            (root / "tests" / "test_billing.py").write_text(
                "def test_charge():\n    assert 10 == 10\n",
                encoding="utf-8",
            )

            add_feature(
                root,
                "FEAT_BILLING",
                files=["src/billing.py"],
                tests=["tests/test_billing.py"],
                symbols=["charge"],
                verify_cmd="python3 -m unittest",
                constraint="Must process charges idempotently",
                ears=["WHEN a charge is submitted, THE SYSTEM SHALL process it idempotently."],
            )
            compile_and_bump(root)

            docs_created = generate_all_docs(root)
            self.assertTrue(any(p.endswith("ARCHITECTURE.md") for p in docs_created))
            arch_txt = (root / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8")
            self.assertIn("Feature Topology & Stage Status", arch_txt)
            self.assertIn("FEAT_BILLING", arch_txt)

            iface_txt = (root / "docs" / "INTERFACE_REFERENCE.md").read_text(encoding="utf-8")
            self.assertIn("EARS Requirements", iface_txt)
            self.assertIn("src/billing.py", iface_txt)
            self.assertIn("charge", iface_txt)
            self.assertIn("python3 -m unittest", iface_txt)

            cl_txt = generate_changelog(root, write_file=True)
            self.assertIn("Must process charges idempotently", cl_txt)

            notes_txt = generate_release_notes(root, write_file=True)
            self.assertIn("What's New & Highlights", notes_txt)
            self.assertIn("WHEN a charge is submitted", notes_txt)

            pr_files = generate_pr_and_release_templates(root)
            self.assertTrue(pr_files)
            pr_txt = (root / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
            self.assertIn("Affected Features (Blast Radius)", pr_txt)
            self.assertIn("FEAT_BILLING", pr_txt)

            # Commit synthesis from staged files
            synth_feat = synthesize_commit_message(root, staged_files=["src/billing.py"])
            self.assertTrue(synth_feat.startswith("feat(billing):"), msg=synth_feat)

            synth_docs = synthesize_commit_message(root, staged_files=["docs/README.md"])
            self.assertTrue(synth_docs.startswith("docs(docs):"), msg=synth_docs)

            # Human-first priority vs auto-synthesis
            manual = git_commit_governed(root, message="fix(billing): preserve manual title", dry_run=True)
            self.assertTrue(manual["ok"])
            self.assertFalse(manual["synthesized"])
            self.assertIn("fix(billing): preserve manual title", manual["message"])
            self.assertIn("Human-Summary:", manual["message"])

            subprocess.run(["git", "add", "src/billing.py"], cwd=tmp, check=True, capture_output=True)
            auto_res = git_commit_governed(root, message=None, dry_run=True)
            self.assertTrue(auto_res["ok"])
            self.assertTrue(auto_res["synthesized"])
            self.assertTrue(auto_res["message"].startswith("feat(billing):"))
            self.assertIn("Human-Summary:", auto_res["message"])


    def test_synthesize_commit_message_test_and_chore_fallbacks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scaffold_governance(root, profile="generic")
            test_msg = synthesize_commit_message(root, staged_files=["tests/test_smoke.py"])
            self.assertEqual(test_msg, "test(tests): update test_smoke.py")

            chore_msg = synthesize_commit_message(root, staged_files=["pyproject.toml"])
            self.assertEqual(chore_msg, "chore(didsemver): update pyproject.toml")


if __name__ == "__main__":
    unittest.main()
