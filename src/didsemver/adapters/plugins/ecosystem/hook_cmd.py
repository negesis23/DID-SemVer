from __future__ import annotations

from didsemver.adapters.plugins.agent_catalog import resolve_cli_invocation


def _hook_cmd(event: str, cli: str, root_arg: str = ".") -> str:
    _, _, _, cli_str = resolve_cli_invocation()
    return f"{cli_str} hook {event} --cli {cli} --root {root_arg}"
