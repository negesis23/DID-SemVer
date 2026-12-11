from __future__ import annotations

from pathlib import Path


def _norm_rel(project_root: Path, file_path: str) -> str:
    if "\x00" in file_path:
        raise ValueError("Null byte in lease path")
    root_res = project_root.resolve()
    p = Path(file_path)
    target = p.resolve() if p.is_absolute() else (project_root / p).resolve()
    try:
        return target.relative_to(root_res).as_posix()
    except ValueError as err:
        raise ValueError(f"Lease path `{file_path}` escapes project root") from err
