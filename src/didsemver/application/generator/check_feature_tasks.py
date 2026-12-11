from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from didsemver.domain.models import Category
from didsemver.domain.topology import resolve_feature_dir


def check_feature_tasks(
    project_root: Path,
    feature_name: str,
    tasks: Optional[List[str]] = None,
    all_tasks: bool = True,
    check_specs: bool = True,
) -> Dict[str, Any]:
    """Check off [ ] -> [x] in FEAT_*/TASKS.md (and optionally SPECS.md) without manual editing."""
    feat, fdir = resolve_feature_dir(project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name, feature_name)
    if not fdir.is_dir():
        return {"ok": False, "error": f"Feature `{feat}` not found."}

    updated_files: List[str] = []
    checked_count = 0
    targets = [fdir / "TASKS.md"]
    if check_specs:
        targets.append(fdir / "SPECS.md")

    wanted = {t.strip().upper() for t in (tasks or []) if t.strip()}
    for fp in targets:
        if not fp.is_file():
            continue
        lines = fp.read_text(encoding="utf-8").splitlines(keepends=True)
        changed = False
        new_lines: List[str] = []
        for ln in lines:
            if ln.startswith("- [ ] "):
                if fp.name == "SPECS.md" or all_tasks or not wanted or any(w in ln.upper() for w in wanted):
                    new_lines.append("- [x] " + ln[6:])
                    checked_count += 1
                    changed = True
                    continue
            new_lines.append(ln)
        if changed:
            fp.write_text("".join(new_lines), encoding="utf-8")
            updated_files.append(str(fp))

    return {"ok": True, "feature": feat, "checked_count": checked_count, "updated_files": updated_files}
