"""End-to-End Subprocess Tests for DID-SemVer v3 CLI, Official Hooks (Exit 2), Worktree Swarm & TUI."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestCliGitTuiE2E(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="did_e2e_"))
        self.pkg_root = str(Path(__file__).resolve().parent.parent / "src")
        self.env = dict(os.environ, PYTHONPATH=self.pkg_root, DIDSEMVER_KEY_DIR=str(self.tmp / ".ext_keys"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(
        self,
        *args: str,
        stdin_data: str | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        p = subprocess.run(
            [sys.executable, "-m", "didsemver", *args, "--root", str(self.tmp)], env=self.env,
            input=stdin_data, text=True, capture_output=True,
        )
        if check and p.returncode != 0:
            self.fail(f"CLI {args} failed ({p.returncode}):\nSTDOUT: {p.stdout}\nSTDERR: {p.stderr}")
        return p

    def test_cli_init_verify_hook_exit2_worktree_swarm_and_tui(self) -> None:
        self._run("init", "--profile", "cli")
        self._run("plugin", "all")

        ver_res = json.loads(self._run("verify", "--json").stdout)
        self.assertTrue(ver_res["ok"])
        self.assertEqual(ver_res["manifest_state"], "valid")

        # Official CLI Hook subprocess must exit 2 on tamper attempt
        hk_bad = self._run(
            "hook", "PreToolUse", "--cli", "claude",
            stdin_data=json.dumps({"tool_input": {"file_path": ".agent-gov/MANIFEST.lock", "content": "{}"}}),
            check=False,
        )
        self.assertEqual(hk_bad.returncode, 2)
        self.assertEqual(json.loads(hk_bad.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

        # Worktree-isolated consensus swarm
        sw = self._run("swarm", "--worktree")
        self.assertIn("Passed: ['FEAT_CORE']", sw.stdout)
        self.assertTrue((self.tmp / ".agent-gov/SWARM_LOG.jsonl").is_file())

        # Rich TUI non-TTY render
        tui_out = self._run("tui", "--tab", "semver").stdout
        self.assertIn("DUAL-LAYER", tui_out)


if __name__ == "__main__":
    unittest.main()
