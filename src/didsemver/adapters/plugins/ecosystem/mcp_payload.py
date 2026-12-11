from __future__ import annotations

from didsemver.adapters.plugins.agent_catalog import resolve_cli_invocation


def _mcp_payload() -> dict:
    cmd, base_args, env, _ = resolve_cli_invocation()
    entry: dict[str, object] = {
        "command": cmd,
        "args": [*base_args, "mcp", "--root", "."],
    }
    if env:
        entry["env"] = env
    return {"mcpServers": {"didsemver": entry}}
