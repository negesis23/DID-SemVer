from __future__ import annotations

from jinja2 import Environment, FileSystemLoader

from didsemver.application.generator.generator_constants import TEMPLATES_DIR


def _jinja_env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False, keep_trailing_newline=True,
    )
