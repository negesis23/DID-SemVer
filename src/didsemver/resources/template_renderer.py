from __future__ import annotations

from functools import lru_cache
from importlib.resources import files as _pkg_files
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader

TEMPLATES_ROOT = Path(str(_pkg_files("didsemver.resources").joinpath("templates")))


@lru_cache(maxsize=1)
def get_jinja_env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATES_ROOT)), autoescape=False, keep_trailing_newline=True,
    )


def render_template(template_rel_path: str, **context: Any) -> str:
    return get_jinja_env().get_template(template_rel_path).render(**context)
