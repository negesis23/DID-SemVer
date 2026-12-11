"""Comprehensive v3.1 Tests: Feature Lifecycle, Diagnostics, Conventional Commits, VCS & CLI UX."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.git.hooks import install_all_git_hooks
from didsemver.adapters.git.ops import ensure_git_repo, git_branch, git_commit_governed, git_tag_semver
from didsemver.adapters.git.release import execute_governed_release, generate_changelog
from didsemver.adapters.plugins.ecosystem import install_plugin_ecosystem
from didsemver.application.diagnostics import (
    compute_blast_radius,
    diff_governance,
    doctor_governance,
    export_governance_bundle,
)
from didsemver.application.generator import (
    add_feature,
    add_rule,
    deprecate_feature,
    list_features,
    remove_feature,
    scaffold_governance,
)
from didsemver.application.hooks.gatekeeper import evaluate_hook_gate
from didsemver.domain.compiler import compile_and_bump, validate_governance
from didsemver.domain.conventional import (
    compute_semver_bump_from_commits,
    parse_conventional_commit,
    validate_commit_message,
)
from didsemver.domain.models import Stage


class TestV31LifecycleAndConventionalGit(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        os.environ["DIDSEMVER_KEY_DIR"] = str(self.root / ".ext_keys")
        os.environ["PYTHONPATH"] = str(Path(__file__).resolve().parent.parent / "src")
        scaffold_governance(self.root, profile="generic")
        compile_and_bump(self.root)

    def tearDown(self) -> None:
        os.environ.pop("DIDSEMVER_KEY_DIR", None)
        self.tmp.cleanup()

    def test_feature_lifecycle_anticollision_and_no_dangling_refs(self) -> None:
        # Adding features on generic profile must not produce REF_DANGLING
        add_feature(self.root, "AUTH_LOGIN")
        add_feature(self.root, "AUTH_OAUTH")
        snap = validate_governance(self.root)
        self.assertTrue(snap.gatekeeper_passed, f"Unexpected violations: {snap.violations}")

        # Verify zero rule_id collision between AUTH_LOGIN and AUTH_OAUTH
        feats = {f["feature"]: f for f in list_features(self.root)}
        self.assertIn("FEAT_AUTH_LOGIN", feats)
        self.assertIn("FEAT_AUTH_OAUTH", feats)

        # Add rule with reverse dependency and verify blast radius (2 hops)
        res_r1 = add_rule(self.root, "AUTH_LOGIN", "AUTL-99.1", "Token Check")
        self.assertTrue(res_r1["ok"])
        sp_oauth = self.root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / "FEAT_AUTH_OAUTH" / "SPECS.md"
        sp_oauth.write_text(
            sp_oauth.read_text(encoding="utf-8")
            + "\n## [RULE: AUTO-99.1] OAuth Token\n```yaml didsemver\ndepends: [AUTL-99.1]\n```\n",
            encoding="utf-8",
        )
        sp_core = self.root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / "FEAT_CORE" / "SPECS.md"
        sp_core.write_text(
            sp_core.read_text(encoding="utf-8")
            + "\n## [RULE: CORE-99.1] Core Uses OAuth\n```yaml didsemver\ndepends: [AUTO-99.1]\n```\n",
            encoding="utf-8",
        )
        blast = compute_blast_radius(self.root, "AUTL-99.1")
        self.assertEqual(blast["direct_count"], 1)
        self.assertEqual(blast["impacted_count"], 2)

        # remove_feature blocks when reverse dependency exists
        rem_blocked = remove_feature(self.root, "AUTH_LOGIN")
        self.assertFalse(rem_blocked["ok"])

        # deprecate_feature + forced archive succeeds
        dep_res = deprecate_feature(self.root, "AUTH_OAUTH")
        self.assertEqual(dep_res["status"], "deprecated")
        rem_ok = remove_feature(self.root, "AUTH_LOGIN", archive=True, force=True)
        self.assertTrue(rem_ok["ok"])
        self.assertTrue((self.root / ".agent-gov" / "archive" / "FEAT_AUTH_LOGIN").is_dir())

    def test_validate_readonly_diff_doctor_export_and_demote(self) -> None:
        before_lock = (self.root / ".agent-gov" / "MANIFEST.lock").read_text(encoding="utf-8")
        add_feature(self.root, "BILLING")
        # validate must NOT mutate MANIFEST.lock
        snap_val = validate_governance(self.root)
        self.assertTrue(snap_val.gatekeeper_passed)
        after_lock = (self.root / ".agent-gov" / "MANIFEST.lock").read_text(encoding="utf-8")
        self.assertEqual(before_lock, after_lock)

        # diff detects added feature & rules
        d = diff_governance(self.root)
        self.assertIn("FEAT_BILLING", d["added_features"])
        self.assertGreater(len(d["added_rules"]), 0)

        # doctor detects and fixes orphan features.json entry
        fj = self.root / ".agent-gov" / "features.json"
        data = json.loads(fj.read_text(encoding="utf-8"))
        data["FEAT_GHOST"] = {"status": "active", "baseline_source_merkle": "deadbeef"}
        fj.write_text(json.dumps(data), encoding="utf-8")
        doc1 = doctor_governance(self.root, fix=False)
        self.assertTrue(any(i["code"] == "ORPHAN_FEATURE_META" for i in doc1["issues"]))
        doc2 = doctor_governance(self.root, fix=True)
        self.assertTrue(any("FEAT_GHOST" in r for r in doc2["repaired"]))

        # export bundle excludes private keys
        exp = export_governance_bundle(self.root)
        self.assertTrue(exp["ok"])
        with zipfile.ZipFile(exp["bundle"], "r") as zf:
            names = zf.namelist()
            self.assertFalse(any("/.keys/" in n for n in names))
            self.assertTrue(any("MANIFEST.lock" in n for n in names))

        # promote/demote stage
        compile_and_bump(self.root, promote_stage=Stage.PRT, dry_run=True)
        self.assertEqual(scan_governance(self.root).version.stage, Stage.DRF)

    def test_conventional_commits_git_hooks_changelog_prepend_and_branch_protection(self) -> None:
        # Parser & validator
        self.assertTrue(validate_commit_message("feat(api): add rate limiter")[0])
        self.assertFalse(validate_commit_message("wip random stuff")[0])
        self.assertEqual(compute_semver_bump_from_commits(["fix: bug", "feat(ui): button"]), "MINOR")
        self.assertEqual(compute_semver_bump_from_commits(["feat!: drop legacy api"]), "MAJOR")
        cc = parse_conventional_commit("feat(core): new engine\n\nBREAKING CHANGE: removed v1")
        self.assertTrue(cc.valid and cc.breaking)

        # Hook GitCommitMsg vetoes invalid commit and allows valid one
        ok_bad, _ = evaluate_hook_gate(self.root, "GitCommitMsg", {"message": "bad commit msg"})
        ok_good, _ = evaluate_hook_gate(
            self.root, "GitCommitMsg", {"message": "fix(cli): handle missing flag"},
        )
        self.assertFalse(ok_bad)
        self.assertTrue(ok_good)

        # Git repo, hooks, branch protection & changelog prepend
        ensure_git_repo(self.root)
        install_all_git_hooks(self.root)
        self.assertIn(
            "validate --root . --strict",
            (self.root / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "GitCommitMsg", (self.root / ".git" / "hooks" / "commit-msg").read_text(encoding="utf-8"),
        )
        # Remove hook scripts before git commit in sandboxed /tmp
        for hk in (self.root / ".git" / "hooks").iterdir():
            if hk.is_file() and not hk.name.endswith(".sample"):
                hk.unlink()

        c1 = git_commit_governed(self.root, "feat(core): initial governed commit")
        self.assertTrue(c1["ok"], c1)
        t1 = git_tag_semver(self.root)
        self.assertTrue(t1["ok"], t1)
        generate_changelog(self.root, write_file=True)

        # Bump MINOR via feat commit and verify CHANGELOG prepends without losing previous version
        c2 = git_commit_governed(self.root, "feat(billing): add invoice export")
        self.assertTrue(c2["ok"])
        snap2 = compile_and_bump(self.root)
        self.assertGreaterEqual(snap2.version.k3_minor, 1)
        cl2 = generate_changelog(self.root, write_file=True)
        self.assertIn(f"## [{snap2.version.short_format()}]", cl2)
        self.assertIn(f"## [{t1['short_version']}]", cl2)

        # Branch protection prevents deleting main/master without force
        subprocess.run(["git", "branch", "-M", "main"], cwd=str(self.root), check=True, capture_output=True)
        bp = git_branch(self.root, action="delete", name="main")
        self.assertFalse(bp["ok"])
        self.assertIn("Branch Protection Veto", bp["error"])

        # Dry-run release
        rel_dry = execute_governed_release(self.root, dry_run=True)
        self.assertTrue(rel_dry["ok"] and rel_dry["dry_run"])

    def test_cli_ux_version_root_order_and_plugin_isolation(self) -> None:
        # --version works
        pv = subprocess.run(
            [sys.executable, "-m", "didsemver", "--version"],
            capture_output=True,
            text=True,
            check=True,
            env={
                **__import__("os").environ,
                "PYTHONPATH": str(Path(__file__).resolve().parent.parent / "src"),
            },
        )
        self.assertIn("0.1.0", pv.stdout)

        # --root BEFORE subcommand works
        pval = subprocess.run(
            [sys.executable, "-m", "didsemver", "--root", str(self.root), "validate", "--json"],
            capture_output=True, text=True, check=True,
        )
        self.assertTrue(json.loads(pval.stdout)["gatekeeper_passed"])

        # lease acquire without --file fails with exit code 1 (no silent list fallback)
        ple = subprocess.run(
            [sys.executable, "-m", "didsemver", "lease", "acquire", "--root", str(self.root)],
            capture_output=True, text=True,
        )
        self.assertEqual(ple.returncode, 1)

        # Plugin target isolation: zed does not write .cursor
        zed_files = install_plugin_ecosystem(self.root, target="zed")
        self.assertTrue(any(".zed/settings.json" in f for f in zed_files))
        self.assertFalse((self.root / ".cursor").exists())


if __name__ == "__main__":
    unittest.main()
