from __future__ import annotations

from importlib.resources import files as _pkg_files
from pathlib import Path

TEMPLATES_DIR = Path(str(_pkg_files("didsemver.resources").joinpath("templates")))
