from __future__ import annotations

from didsemver.ui.console import stderr_console


def emit_error(message: str, code: str = "ERR_GENERIC", hint: str = "") -> None:
    """Emit actionable error messages strictly to stderr."""
    detail = f"[bold red]Error [{code}]:[/] {message}"
    if hint:
        detail += f"\n[dim]Hint: {hint}[/]"
    stderr_console.print(detail)
