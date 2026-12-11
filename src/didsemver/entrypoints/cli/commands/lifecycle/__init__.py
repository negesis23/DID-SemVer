from __future__ import annotations

from didsemver.entrypoints.cli.commands.lifecycle.handle import handle  # noqa: F401
from didsemver.entrypoints.cli.commands.lifecycle.register_commands import register_commands  # noqa: F401

__all__ = ['handle', 'register_commands']
