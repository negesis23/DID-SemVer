from __future__ import annotations

from didsemver.adapters.plugins.agent_catalog.agent_catalog_constants import AGENT_SPECS
from didsemver.adapters.plugins.agent_catalog.jinja_env import _jinja_env
from didsemver.adapters.plugins.agent_catalog.resolve_cli_invocation import resolve_cli_invocation


def render_codex_toml() -> str:
    cmd, base_args, env, cli_str = resolve_cli_invocation()
    agents = [{"name": n, "description": d, "ckey": ckey} for n, d, _, _, ckey in AGENT_SPECS]
    return _jinja_env().get_template("codex.toml.j2").render(
        mcp_command=cmd,
        mcp_args=[*base_args, "mcp", "--root", "."],
        mcp_env=env,
        agents=agents,
        cli_str=cli_str,
    )
