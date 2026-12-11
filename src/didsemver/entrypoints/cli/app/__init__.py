from __future__ import annotations

from didsemver.entrypoints.cli.app.app_constants import (  # noqa: F401
    _ADOPT_SWARM_CMDS,
    _GOV_CMDS,
    _LIFE_CMDS,
    _SYS_CMDS,
)
from didsemver.entrypoints.cli.app.build_parser import _build_parser  # noqa: F401
from didsemver.entrypoints.cli.app.common_parent import _common_parent  # noqa: F401
from didsemver.entrypoints.cli.app.dispatch import _dispatch  # noqa: F401
from didsemver.entrypoints.cli.app.install_signal_handlers import _install_signal_handlers  # noqa: F401
from didsemver.entrypoints.cli.app.main import main  # noqa: F401

__all__ = ['main']
