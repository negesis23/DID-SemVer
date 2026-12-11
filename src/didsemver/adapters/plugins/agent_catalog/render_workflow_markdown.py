from __future__ import annotations

from didsemver.adapters.plugins.agent_catalog.jinja_env import _jinja_env
from didsemver.adapters.plugins.agent_catalog.resolve_cli_invocation import resolve_cli_invocation
from didsemver.adapters.plugins.agent_catalog.workflow_steps import _workflow_steps


def render_workflow_markdown(name: str, desc: str) -> str:
    _, _, _, cli_str = resolve_cli_invocation()
    return _jinja_env().get_template("workflow.md.j2").render(
        name=name,
        description=desc,
        steps=_workflow_steps(name, cli_str),
    )
