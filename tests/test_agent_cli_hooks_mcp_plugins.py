"""Strict Agent-CLI Tests: Hooks (Claude/Antigravity/Codex/Cursor), MCP Stdio, Plugins & Swarm."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from didsemver.adapters.plugins.ecosystem import install_plugin_ecosystem
from didsemver.application.generator import scaffold_governance
from didsemver.application.hooks.gatekeeper import evaluate_hook_gate, format_hook_response
from didsemver.domain.compiler import compile_and_bump


class TestAgentCliHooksMcpPlugins(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="did_cli_"))
        os.environ["DIDSEMVER_KEY_DIR"] = str(self.tmp / ".ext_keys")
        scaffold_governance(self.tmp, profile="generic")
        self.snap = compile_and_bump(self.tmp)

    def tearDown(self) -> None:
        os.environ.pop("DIDSEMVER_KEY_DIR", None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_hooks_block_tampering_secrets_and_dangerous_bash(self) -> None:
        # 1. Claude PreToolUse trying to overwrite MANIFEST.lock -> DENY
        ok, reason = evaluate_hook_gate(
            self.tmp, "PreToolUse",
            {"tool_name": "Write", "tool_input": {"file_path": ".agent-gov/MANIFEST.lock", "content": "{}"}},
        )
        self.assertFalse(ok)
        self.assertIn("Security Veto", reason)
        claude_resp = json.loads(format_hook_response("claude", "PreToolUse", ok, reason))
        self.assertEqual(claude_resp["hookSpecificOutput"]["permissionDecision"], "deny")

        # 2. Antigravity BeforeTool with hardcoded secret -> DENY
        ok2, _ = evaluate_hook_gate(
            self.tmp, "BeforeTool",
            {"tool_input": {"file_path": "src/app.py", "content": "KEY = 'sk_live_1234567890abcdef1234'"}},
        )
        self.assertFalse(ok2)

        # 3. Cursor preToolUse with eval() -> DENY
        ok3, reason3 = evaluate_hook_gate(
            self.tmp, "preToolUse",
            {"tool_input": {"file_path": "src/app.py", "content": "x = eval(user_in)"}},
        )
        self.assertFalse(ok3)
        cursor_resp = json.loads(format_hook_response("cursor", "preToolUse", ok3, reason3))
        self.assertEqual(cursor_resp["permission"], "deny")

        # 4. Codex PreToolUse with git commit --no-verify -> DENY (hookSpecificOutput schema)
        ok4, reason4 = evaluate_hook_gate(
            self.tmp, "PreToolUse", {"tool_input": {"command": "git commit -m 'x' --no-verify"}},
        )
        self.assertFalse(ok4)
        codex_deny = json.loads(format_hook_response("codex", "PreToolUse", ok4, reason4))
        self.assertEqual(codex_deny["hookSpecificOutput"]["hookEventName"], "PreToolUse")
        self.assertEqual(codex_deny["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertNotIn("decision", codex_deny)

        # 5. Legitimate edit -> ALLOW (Codex PreToolUse returns {})
        ok5, reason5 = evaluate_hook_gate(
            self.tmp,
            "PreToolUse",
            {"tool_input": {
                "file_path": "src/app.py",
                "content": "def add(a: int, b: int) -> int:\n    return a + b\n",
            }},
        )
        self.assertTrue(ok5)
        self.assertEqual(json.loads(format_hook_response("codex", "PreToolUse", ok5, reason5)), {})

        # 6. Codex SessionStart & Stop hook JSON schemas
        codex_ss = json.loads(format_hook_response("codex", "SessionStart", True, "Lean index"))
        self.assertEqual(codex_ss["hookSpecificOutput"]["additionalContext"], "Lean index")
        self.assertEqual(json.loads(format_hook_response("codex", "Stop", True, "ok")), {})
        codex_stop_blk = json.loads(format_hook_response("codex", "Stop", False, "blocked"))
        self.assertEqual(codex_stop_blk["decision"], "block")

    def test_plugin_autodetection_all_clis_and_non_overlapping_isolation(self) -> None:
        install_plugin_ecosystem(self.tmp, "codex")
        install_plugin_ecosystem(self.tmp, "claude")
        install_plugin_ecosystem(self.tmp, "all")

        self.assertTrue((self.tmp / ".mcp.json").is_file())
        self.assertTrue((self.tmp / ".antigravity/mcp.json").is_file())
        self.assertTrue((self.tmp / ".cursor/mcp.json").is_file())
        self.assertTrue((self.tmp / ".zed/settings.json").is_file())

        cs = json.loads((self.tmp / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertTrue(cs.get("enableAllProjectMcpServers"))
        self.assertIn("didsemver", cs.get("enabledMcpjsonServers", []))

        codex_toml = (self.tmp / ".codex/config.toml").read_text(encoding="utf-8")
        self.assertIn("[mcp_servers.didsemver]", codex_toml)
        self.assertIn("[agents.feature_worker]", codex_toml)

        self.assertEqual(len(list((self.tmp / ".claude/agents").glob("didsemver-*.md"))), 9)
        self.assertEqual(len(list((self.tmp / ".cursor/agents").glob("didsemver-*.md"))), 9)
        self.assertEqual(len(list((self.tmp / ".agents/workflows").glob("didsemver-*.md"))), 9)

        # All 9 skills exist in every CLI skill root and isolated plugin bundle
        for skill_root in (
            ".agents/skills",
            ".claude/skills",
            ".codex/skills",
            "plugins/didsemver-claude/skills",
            "plugins/didsemver-codex/skills",
        ):
            self.assertEqual(len(list((self.tmp / skill_root).glob("didsemver-*/SKILL.md"))), 9, skill_root)

        # Marketplaces & isolated plugin manifests
        codex_mkt = json.loads((self.tmp / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(codex_mkt["plugins"][0]["source"]["path"], "./plugins/didsemver-codex")
        codex_manifest = json.loads(
            (self.tmp / "plugins/didsemver-codex/.codex-plugin/plugin.json").read_text(encoding="utf-8"),
        )
        self.assertNotIn("hooks", codex_manifest)
        self.assertEqual(codex_manifest["mcpServers"], "./.mcp.json")

        claude_mkt = json.loads((self.tmp / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(claude_mkt["plugins"][0]["source"], "./plugins/didsemver-claude")
        claude_manifest = json.loads(
            (self.tmp / "plugins/didsemver-claude/.claude-plugin/plugin.json").read_text(encoding="utf-8"),
        )
        self.assertEqual(claude_manifest["license"], "MIT")
        self.assertIsInstance(claude_manifest["mcpServers"], dict)
        self.assertIn("didsemver", claude_manifest["mcpServers"])

        # Codex and Claude plugin hooks never overwrite each other
        codex_hooks_txt = (self.tmp / "plugins/didsemver-codex/hooks/hooks.json").read_text(encoding="utf-8")
        claude_hooks_txt = (
            self.tmp / "plugins/didsemver-claude/hooks/hooks.json"
        ).read_text(encoding="utf-8")
        self.assertIn("--cli codex", codex_hooks_txt)
        self.assertNotIn("CLAUDE_PROJECT_DIR", codex_hooks_txt)
        self.assertIn("--cli claude", claude_hooks_txt)
        self.assertIn("CLAUDE_PROJECT_DIR", claude_hooks_txt)

    def test_mcp_stdio_full_protocol(self) -> None:
        pkg_root = str(Path(__file__).resolve().parent.parent / "src")
        env = dict(os.environ, PYTHONPATH=pkg_root)
        reqs = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
            json.dumps({
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "didsemver_verify_integrity", "arguments": {"root": str(self.tmp)}},
            }),
            json.dumps({
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "didsemver_resolve",
                    "arguments": {"root": str(self.tmp), "query": self.snap.version.gov_digest()},
                },
            }),
            json.dumps({
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "nonexistent_tool", "arguments": {}},
            }),
        ]) + "\n"
        proc = subprocess.run(
            [sys.executable, "-m", "didsemver", "mcp", "--root", str(self.tmp)], input=reqs, env=env,
            text=True, capture_output=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        resps = [json.loads(ln) for ln in proc.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(resps), 5)
        self.assertEqual(resps[0]["result"]["serverInfo"]["version"], "0.1.0")
        integ = json.loads(resps[2]["result"]["content"][0]["text"])
        self.assertEqual(integ["manifest_state"], "valid")
        self.assertTrue(integ["ledger_chain_ok"])
        resolved = json.loads(resps[3]["result"]["content"][0]["text"])
        self.assertTrue(resolved["found"])
        self.assertIn("error", resps[4])


if __name__ == "__main__":
    unittest.main()
