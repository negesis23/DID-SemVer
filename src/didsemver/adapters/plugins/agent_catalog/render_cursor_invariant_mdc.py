from __future__ import annotations

from typing import List

from didsemver.adapters.plugins.agent_catalog.jinja_env import _jinja_env


def render_cursor_invariant_mdc(rule_id: str, title: str, constraint: str, globs: List[str]) -> str:
    return _jinja_env().get_template("cursor_invariant.mdc.j2").render(
        rule_id=rule_id,
        title=title,
        constraint=constraint,
        globs=globs,
    )
