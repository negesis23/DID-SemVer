from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Any, Dict, Optional

from didsemver.adapters.analysis.scanner import scan_governance


def export_governance_bundle(project_root: Path, output_path: Optional[Path] = None) -> Dict[str, Any]:
    gov_dir = project_root / ".agent-gov"
    if not gov_dir.is_dir():
        return {"ok": False, "error": ".agent-gov directory not found"}
    snap = scan_governance(project_root)
    out = output_path or (project_root / f"didsemver-audit-v{snap.version.short_format()}.zip")
    out.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(gov_dir.rglob("*")):
            if p.is_dir():
                continue
            rel = p.relative_to(project_root).as_posix()
            # Never export private keys or worktrees
            if "/.keys/" in rel or "/.worktrees/" in rel or rel.endswith(".key"):
                continue
            zf.write(p, arcname=rel)
            count += 1
    return {"ok": True, "bundle": str(out), "files_count": count, "short_version": snap.version.short_format()}
