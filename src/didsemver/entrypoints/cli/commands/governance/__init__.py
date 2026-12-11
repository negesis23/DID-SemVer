from __future__ import annotations

from didsemver.entrypoints.cli.commands.governance.handle import handle  # noqa: F401
from didsemver.entrypoints.cli.commands.governance.register_commands import register_commands  # noqa: F401

__all__ = ['handle', 'register_commands']
