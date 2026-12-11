from __future__ import annotations

import os
import sys


def is_ci_or_non_interactive() -> bool:
    return bool(os.environ.get("CI")) or not sys.stdout.isatty()
