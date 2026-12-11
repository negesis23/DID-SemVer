from __future__ import annotations

from didsemver.adapters.plugins.agent_catalog.jinja_env import _jinja_env
from didsemver.adapters.plugins.agent_catalog.resolve_cli_invocation import resolve_cli_invocation


def render_reference_markdown(ref_name: str) -> str:
    _, _, _, cli_str = resolve_cli_invocation()
    return _jinja_env().get_template(f"references/{ref_name}.j2").render(cli_str=cli_str)
