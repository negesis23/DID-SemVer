from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from didsemver.adapters.config import load_config
from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.run_git import _run_git


def git_log_governed(project_root: Path, limit: Optional[int] = None, since_tag: Optional[str] = None) -> List[Dict[str, str]]:
    ensure_git_repo(project_root)
    eff_limit = limit if limit is not None else load_config(project_root).git.log_limit
    rev_range = f"{since_tag}..HEAD" if since_tag else "HEAD"
    rc, out, _ = _run_git(project_root, ["log", rev_range, f"-n{eff_limit}", "--pretty=format:%h|%an|%ad|%s%x1f%b%x1e", "--date=short"])
    if rc != 0 or not out:
        return []
    entries: List[Dict[str, str]] = []
    for chunk in out.split("\x1e"):
        chunk = chunk.strip()
        if not chunk:
            continue
        meta_body = chunk.split("\x1f", 1)
        parts = meta_body[0].split("|", 3)
        if len(parts) == 4:
            entries.append({
                "hash": parts[0],
                "author": parts[1],
                "date": parts[2],
                "subject": parts[3],
                "body": meta_body[1].strip() if len(meta_body) > 1 else "",
            })
    return entries
