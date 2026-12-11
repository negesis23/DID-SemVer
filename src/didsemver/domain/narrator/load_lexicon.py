from __future__ import annotations

from importlib.resources import files as _pkg_files
from pathlib import Path
from typing import Any

import yaml


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_lexicon(
    project_root: Path | None = None,
    override_rel_path: str = ".agent-gov/lexicon.yaml",
    inline_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    raw_builtin = _pkg_files("didsemver.resources").joinpath("lexicon.yaml").read_text(encoding="utf-8")
    data: dict[str, Any] = yaml.safe_load(raw_builtin) or {}

    if project_root is not None and override_rel_path:
        ov_path = Path(override_rel_path)
        if not ov_path.is_absolute():
            ov_path = project_root / ov_path
        if ov_path.is_file():
            try:
                ov_data = yaml.safe_load(ov_path.read_text(encoding="utf-8"))
                if isinstance(ov_data, dict):
                    data = _deep_merge(data, ov_data)
            except Exception:
                pass

    if inline_override and isinstance(inline_override, dict):
        data = _deep_merge(data, inline_override)
    return data
