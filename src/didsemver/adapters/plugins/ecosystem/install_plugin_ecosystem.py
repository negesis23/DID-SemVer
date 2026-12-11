from __future__ import annotations

import json
from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.plugins.agent_catalog import (
    AGENT_SPECS,
    REFERENCE_FILES,
    render_agent_markdown,
    render_codex_toml,
    render_cursor_invariant_mdc,
    render_playbook_markdown,
    render_reference_markdown,
    render_skill_markdown,
    render_workflow_markdown,
    resolve_cli_invocation,
)
from didsemver.adapters.plugins.ecosystem.hook_cmd import _hook_cmd
from didsemver.adapters.plugins.ecosystem.mcp_payload import _mcp_payload
from didsemver.domain.models import Category
from didsemver.resources.template_renderer import render_template

_PLUGIN_DESC = (
    "Universal Dual-Layer DID-SemVer governance, official hooks, MCP, and isolated subagent swarm."
)


def install_plugin_ecosystem(project_root: Path, target: str = "all") -> list[str]:
    target = target.lower().strip()
    created: list[str] = []

    def _write(rel: str, content: str) -> None:
        p = project_root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        created.append(str(p))

    def _install_skill_bundle(base_dir: str) -> None:
        _write(f"{base_dir}/SKILL.md", skill_md)
        for ref_name in REFERENCE_FILES:
            _write(f"{base_dir}/references/{ref_name}", ref_contents[ref_name])

    def _install_all_skills(skills_root: str) -> None:
        _install_skill_bundle(f"{skills_root}/didsemver-orchestrator")
        for name, desc, _, _, _ in AGENT_SPECS:
            if name != "didsemver-orchestrator":
                _write(
                    f"{skills_root}/{name}/SKILL.md",
                    render_agent_markdown(name, desc, include_tools=False),
                )

    mcp_data = _mcp_payload()
    mcp_json = json.dumps(mcp_data, indent=2) + "\n"
    skill_md = render_skill_markdown()
    playbook_md = render_playbook_markdown()
    ref_contents = {ref_name: render_reference_markdown(ref_name) for ref_name in REFERENCE_FILES}
    plugin_readme = (
        "# DID-SemVer Plugin\n\n"
        "Universal Dual-Layer DID-SemVer governance plugin bundling 9 specialized skills/agents, "
        "lifecycle hooks, and the `didsemver` MCP server (30 tools).\n"
    )

    if target in ("antigravity", "all"):
        _install_all_skills(".agents/skills")
        _write("AGENTS.md", playbook_md)
        _write("GEMINI.md", playbook_md)
        _write(".antigravity/mcp.json", mcp_json)
        _write(".agents/mcp_config.json", mcp_json)
        _write(".agents/plugins/didsemver/plugin.json", json.dumps({
            "name": "didsemver",
            "version": "0.1.0",
            "description": _PLUGIN_DESC,
            "skills": "../../skills/",
            "workflows": "../../workflows/",
            "mcpConfig": "../../mcp_config.json",
            "hooks": "../../hooks.json",
        }, indent=2) + "\n")
        for name, desc, _, _, _ in AGENT_SPECS:
            _write(f".agents/workflows/{name}.md", render_workflow_markdown(name, desc))
        agy_hooks = {
            "hooks": {
                "SessionStart": [{"hooks": [{
                    "type": "command",
                    "command": _hook_cmd("SessionStart", "antigravity"),
                }]}],
                "BeforeTool": [{
                    "matcher": "*",
                    "hooks": [{"type": "command", "command": _hook_cmd("BeforeTool", "antigravity")}],
                }],
                "PreCompress": [{"hooks": [{
                    "type": "command",
                    "command": _hook_cmd("PreCompress", "antigravity"),
                }]}],
                "AfterAgent": [{"hooks": [{
                    "type": "command",
                    "command": _hook_cmd("AfterAgent", "antigravity"),
                }]}],
            }
        }
        agy_hooks_json = json.dumps(agy_hooks, indent=2) + "\n"
        _write(".antigravity/hooks.json", agy_hooks_json)
        _write(".agents/hooks.json", agy_hooks_json)

    if target in ("claude", "plugin", "all"):
        _write(".claude-plugin/plugin.json", json.dumps({
            "name": "didsemver",
            "version": "0.1.0",
            "description": _PLUGIN_DESC,
            "author": {"name": "DID-SemVer Sovereign"},
            "license": "MIT",
            "skills": "./.claude/skills/",
            "agents": "./.claude/agents/",
            "hooks": "./hooks/hooks.json",
            "mcpServers": "./.mcp.json",
        }, indent=2) + "\n")
        _write(".claude-plugin/marketplace.json", json.dumps({
            "name": "didsemver",
            "owner": {"name": "DID-SemVer Sovereign"},
            "description": "DID-SemVer governance plugin marketplace (local).",
            "plugins": [{
                "name": "didsemver",
                "source": "./plugins/didsemver-claude",
                "description": _PLUGIN_DESC,
            }],
        }, indent=2) + "\n")
        claude_root = '"${CLAUDE_PROJECT_DIR}"'
        claude_hooks = {
            "SessionStart": [{"hooks": [{
                "type": "command",
                "command": _hook_cmd("SessionStart", "claude", claude_root),
            }]}],
            "PreToolUse": [
                {
                    "matcher": "Write|Edit|MultiEdit",
                    "hooks": [{"type": "command", "command": _hook_cmd("PreToolUse", "claude", claude_root)}],
                },
                {
                    "matcher": "Bash",
                    "if": "Bash",
                    "hooks": [{"type": "command", "command": _hook_cmd("PreToolUse", "claude", claude_root)}],
                },
            ],
            "SubagentStart": [{"hooks": [{
                "type": "command",
                "command": _hook_cmd("SubagentStart", "claude", claude_root),
            }]}],
            "SubagentStop": [{"hooks": [{
                "type": "command",
                "command": _hook_cmd("SubagentStop", "claude", claude_root),
            }]}],
            "PreCompact": [{"hooks": [{
                "type": "command",
                "command": _hook_cmd("PreCompact", "claude", claude_root),
            }]}],
            "Stop": [{"hooks": [{"type": "command", "command": _hook_cmd("Stop", "claude", claude_root)}]}],
        }
        claude_hooks_json = json.dumps({"hooks": claude_hooks}, indent=2) + "\n"
        claude_settings = {
            "enableAllProjectMcpServers": True,
            "enabledMcpjsonServers": ["didsemver"],
            "hooks": claude_hooks,
        }
        _write(".claude/settings.json", json.dumps(claude_settings, indent=2) + "\n")
        _write("hooks/hooks.json", claude_hooks_json)
        _install_all_skills(".claude/skills")
        _write("CLAUDE.md", playbook_md)
        for name, desc, tools, disallowed, _ in AGENT_SPECS:
            agent_md = render_agent_markdown(
                name, desc, tools=tools, disallowed=disallowed, include_tools=True,
            )
            _write(f".claude/agents/{name}.md", agent_md)
            _write(f"plugins/didsemver-claude/agents/{name}.md", agent_md)

        _install_all_skills("plugins/didsemver-claude/skills")
        _write("plugins/didsemver-claude/hooks/hooks.json", claude_hooks_json)
        _write("plugins/didsemver-claude/README.md", plugin_readme)
        _write("plugins/didsemver-claude/.claude-plugin/plugin.json", json.dumps({
            "name": "didsemver",
            "version": "0.1.0",
            "description": _PLUGIN_DESC,
            "author": {"name": "DID-SemVer Sovereign"},
            "license": "MIT",
            "skills": "./skills/",
            "agents": "./agents/",
            "hooks": "./hooks/hooks.json",
            "mcpServers": mcp_data["mcpServers"],
        }, indent=2) + "\n")

    if target in ("codex", "all"):
        _install_all_skills(".codex/skills")
        _write(".codex/config.toml", render_codex_toml())
        codex_hooks = {"hooks": {
            "SessionStart": [{"hooks": [{"type": "command", "command": _hook_cmd("SessionStart", "codex")}]}],
            "PreToolUse": [{
                "matcher": "Bash|Edit|Write|apply_patch",
                "hooks": [{"type": "command", "command": _hook_cmd("PreToolUse", "codex")}],
            }],
            "PreCompact": [{"hooks": [{"type": "command", "command": _hook_cmd("PreCompact", "codex")}]}],
            "SubagentStop": [{"hooks": [{"type": "command", "command": _hook_cmd("SubagentStop", "codex")}]}],
        }}
        codex_hooks_json = json.dumps(codex_hooks, indent=2) + "\n"
        _write(".codex/hooks.json", codex_hooks_json)
        _write(".agents/plugins/marketplace.json", json.dumps({
            "name": "didsemver",
            "interface": {"displayName": "DID-SemVer"},
            "plugins": [{
                "name": "didsemver",
                "source": {"source": "local", "path": "./plugins/didsemver-codex"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Developer Tools",
            }],
        }, indent=2) + "\n")
        _install_all_skills("plugins/didsemver-codex/skills")
        _write("plugins/didsemver-codex/.mcp.json", mcp_json)
        _write("plugins/didsemver-codex/hooks/hooks.json", codex_hooks_json)
        _write("plugins/didsemver-codex/README.md", plugin_readme)
        _write("plugins/didsemver-codex/.codex-plugin/plugin.json", json.dumps({
            "name": "didsemver",
            "version": "0.1.0",
            "description": _PLUGIN_DESC,
            "author": {"name": "DID-SemVer Sovereign"},
            "license": "MIT",
            "keywords": ["didsemver", "governance", "mcp", "hooks", "semver"],
            "skills": "./skills/",
            "mcpServers": "./.mcp.json",
            "interface": {
                "displayName": "DID-SemVer",
                "shortDescription": "Dual-Layer DID-SemVer governance, MCP, hooks & swarm",
                "category": "Developer Tools",
            },
        }, indent=2) + "\n")

    if target in ("cursor", "all"):
        _write(
            ".cursor/rules/didsemver.mdc",
            render_template("plugins/cursor_always.mdc.j2", playbook_md=playbook_md),
        )
        if (project_root / ".agent-gov").is_dir():
            snap = scan_governance(project_root)
            for inv in (r for r in snap.rules.values() if r.category == Category.K2_INVARIANT):
                globs = [g for c in inv.spec.forbid for g in c.paths]
                if globs:
                    _write(
                        f".cursor/rules/didsemver-{inv.rule_id.lower()}.mdc",
                        render_cursor_invariant_mdc(
                            inv.rule_id, inv.title, inv.spec.constraint, sorted(set(globs)),
                        ),
                    )
        _write(".cursor/mcp.json", mcp_json)
        for name, desc, _, _, _ in AGENT_SPECS:
            _write(f".cursor/agents/{name}.md", render_agent_markdown(name, desc, include_tools=False))
        _write(".cursor/hooks.json", json.dumps({"version": 1, "hooks": {
            "preToolUse": [{"command": _hook_cmd("preToolUse", "cursor"), "failClosed": True}],
            "preCompact": [{"command": _hook_cmd("preCompact", "cursor")}],
            "subagentStop": [{"command": _hook_cmd("subagentStop", "cursor")}],
        }}, indent=2) + "\n")

    if target in ("kilo", "all"):
        _write(".kilocode/rules/didsemver.md", playbook_md)

    if target in ("zed", "all"):
        cmd, base_args, env, _ = resolve_cli_invocation()
        zed_ctx: dict[str, object] = {"path": cmd, "args": [*base_args, "mcp", "--root", "."]}
        if env:
            zed_ctx["env"] = env
        _write(
            ".zed/settings.json",
            json.dumps({"context_servers": {"didsemver": {"command": zed_ctx}}}, indent=2) + "\n",
        )

    if target in ("hermes", "all"):
        _write(
            ".hermes/didsemver.json",
            json.dumps({"governance_root": ".agent-gov", "isolated_subagents": True}, indent=2) + "\n",
        )

    if target in ("claude", "plugin", "cursor", "all"):
        _write(".mcp.json", mcp_json)
    return created
