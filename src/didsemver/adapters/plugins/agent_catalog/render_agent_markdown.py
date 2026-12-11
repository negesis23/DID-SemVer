from __future__ import annotations

from didsemver.adapters.plugins.agent_catalog.jinja_env import _jinja_env
from didsemver.adapters.plugins.agent_catalog.render_playbook_markdown import render_playbook_markdown


def render_agent_markdown(
    name: str,
    desc: str,
    tools: str = "",
    disallowed: str = "",
    include_tools: bool = True,
) -> str:
    body = render_playbook_markdown().strip()
    return _jinja_env().get_template("agent.md.j2").render(
        name=name,
        description=desc,
        tools=tools,
        disallowed=disallowed,
        include_tools=include_tools,
        playbook_body=body,
    )
