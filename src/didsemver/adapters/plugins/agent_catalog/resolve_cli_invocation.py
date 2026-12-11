from __future__ import annotations

import shutil
from typing import Dict, List, Tuple


def resolve_cli_invocation() -> Tuple[str, List[str], Dict[str, str], str]:
    """Return (command, base_args, env, display_str) preferring global `didsemver` binary when installed."""
    if shutil.which("didsemver"):
        return "didsemver", [], {}, "didsemver"
    return "python3", ["-m", "didsemver.entrypoints.cli.app"], {"PYTHONPATH": "."}, "python3 -m didsemver.entrypoints.cli.app"
