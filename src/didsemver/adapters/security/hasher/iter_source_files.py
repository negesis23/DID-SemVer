from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.lang_detector import is_source_code_file
from didsemver.adapters.config import GovConfig


def iter_source_files(project_root: Path, cfg: GovConfig) -> list[Path]:
    ignored = set(cfg.ignore_dirs)
    root_res = project_root.resolve()
    out: list[Path] = []
    for p in sorted(project_root.rglob("*")):
        if p.is_symlink():
            continue
        try:
            p.resolve().relative_to(root_res)
        except ValueError:
            continue
        if is_source_code_file(p, ignored, project_root, max_bytes=cfg.max_file_bytes):
            out.append(p)
    return out
