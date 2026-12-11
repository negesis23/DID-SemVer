from __future__ import annotations

import json
import sys
from typing import Any

from didsemver.ui.console import stdout_console


def emit_output(data: Any, as_json: bool = False) -> None:
    """Emit structured JSON or plain data exclusively to stdout for clean piping."""
    if as_json or isinstance(data, (dict, list)):
        sys.stdout.write(json.dumps(data, indent=2) + "\n")
        sys.stdout.flush()
    else:
        stdout_console.print(data)
