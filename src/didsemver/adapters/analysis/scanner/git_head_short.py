from __future__ import annotations

import subprocess
from pathlib import Path

from didsemver.adapters.config import load_config


def _git_head_short(project_root: Path) -> str:
    try:
        eff_timeout = load_config(project_root).git.command_timeout_s
        p = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=str(project_root), text=True, capture_output=True,
            timeout=eff_timeout,
        )
        return p.stdout.strip() if p.returncode == 0 and p.stdout.strip() else "UNCOMMITTED"
    except Exception:
        return "UNCOMMITTED"
