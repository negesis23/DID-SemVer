from __future__ import annotations

import subprocess
from pathlib import Path

from didsemver.adapters.config import load_config


def _commits_since_last_tag(project_root: Path) -> list[str]:
    if not (project_root / ".git").is_dir():
        return []
    cfg = load_config(project_root)
    eff_timeout = cfg.git.command_timeout_s
    max_commits = cfg.git.changelog_max_commits
    tag_p = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0"], cwd=str(project_root), text=True, capture_output=True,
        timeout=eff_timeout,
    )
    rev_range = f"{tag_p.stdout.strip()}..HEAD" if tag_p.returncode == 0 and tag_p.stdout.strip() else "HEAD"
    log_p = subprocess.run(
        ["git", "log", rev_range, f"-n{max_commits}", "--pretty=format:%B%x1e"], cwd=str(project_root),
        text=True, capture_output=True, timeout=eff_timeout,
    )
    if log_p.returncode != 0 or not log_p.stdout:
        return []
    return [chunk.strip() for chunk in log_p.stdout.split("\x1e") if chunk.strip()]
