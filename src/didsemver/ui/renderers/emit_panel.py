from __future__ import annotations

from typing import Any

from rich.panel import Panel

from didsemver.ui.console import stdout_console
from didsemver.ui.renderers.emit_output import emit_output


def emit_panel(title: str, body: str, as_json: bool = False, raw_data: Any = None) -> None:
    if as_json and raw_data is not None:
        emit_output(raw_data, as_json=True)
        return
    stdout_console.print(Panel.fit(body, title=title))
