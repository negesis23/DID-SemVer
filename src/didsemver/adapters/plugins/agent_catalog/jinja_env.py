from __future__ import annotations

from jinja2 import Environment, FileSystemLoader

from didsemver.adapters.plugins.agent_catalog.agent_catalog_constants import PLUGINS_TEMPLATES_DIR


def _jinja_env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(PLUGINS_TEMPLATES_DIR)), autoescape=False, keep_trailing_newline=True,
    )
