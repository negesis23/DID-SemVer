from __future__ import annotations

import sys

from rich.console import Console

from didsemver.ui.console.is_ci_or_non_interactive import is_ci_or_non_interactive
from didsemver.ui.console.no_color_enabled import no_color_enabled

stdout_console = Console(
    file=sys.stdout,
    no_color=no_color_enabled(),
    force_terminal=False if is_ci_or_non_interactive() else None,
)

stderr_console = Console(
    file=sys.stderr,
    stderr=True,
    no_color=no_color_enabled(),
    force_terminal=False if is_ci_or_non_interactive() else None,
)
