from __future__ import annotations

import argparse
from pathlib import Path

from didsemver.entrypoints.cli.app.app_constants import _ADOPT_SWARM_CMDS, _GOV_CMDS, _LIFE_CMDS, _SYS_CMDS


def _dispatch(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    as_json = bool(getattr(args, "json", False))

    if args.cmd in _GOV_CMDS:
        from didsemver.entrypoints.cli.commands import governance
        return governance.handle(args, root, as_json)
    if args.cmd in _LIFE_CMDS:
        from didsemver.entrypoints.cli.commands import lifecycle
        return lifecycle.handle(args, root, as_json)
    if args.cmd in _ADOPT_SWARM_CMDS:
        from didsemver.entrypoints.cli.commands import adopt_swarm
        return adopt_swarm.handle(args, root, as_json)
    if args.cmd == "git":
        from didsemver.entrypoints.cli.commands import git_ops
        return git_ops.handle(args, root, as_json)
    if args.cmd in _SYS_CMDS:
        from didsemver.entrypoints.cli.commands import system
        return system.handle(args, root, as_json)
    return 1
