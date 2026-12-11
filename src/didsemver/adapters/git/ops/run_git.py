from __future__ import annotations

import subprocess
from pathlib import Path

from didsemver.adapters.config import load_config


def _run_git(
    project_root: Path,
    args: list[str],
    check: bool = False,
    timeout_s: int | None = None,
) -> tuple[int, str, str]:
    eff_timeout = timeout_s if timeout_s is not None else load_config(project_root).git.command_timeout_s
    proc = subprocess.run(
        ["git", *args], cwd=str(project_root), text=True, capture_output=True, timeout=eff_timeout,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
