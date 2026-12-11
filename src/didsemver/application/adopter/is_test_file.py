from __future__ import annotations

from pathlib import Path
from typing import Optional

from didsemver.adapters.config import GovConfig, load_config


def _is_test_file(rel: str, project_root: Optional[Path] = None, cfg: Optional[GovConfig] = None) -> bool:
    eff_cfg = cfg or (load_config(project_root) if project_root is not None else GovConfig())
    test_dirs = frozenset(d.lower() for d in eff_cfg.analysis.test_dirs)
    test_substrings = tuple(eff_cfg.analysis.test_substrings)
    test_camel_suffixes = tuple(eff_cfg.analysis.test_camel_suffixes)

    p = Path(rel)
    name = p.name.lower()
    stem = p.stem
    parts_lower = {part.lower() for part in p.parts[:-1]}
    if parts_lower & test_dirs:
        return True
    if any(h in name for h in test_substrings) or name.endswith(".feature"):
        return True
    return any(stem.endswith(suf) for suf in test_camel_suffixes)
