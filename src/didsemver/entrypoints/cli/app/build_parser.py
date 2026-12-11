from __future__ import annotations

import argparse

from didsemver import __version__ as VERSION
from didsemver.entrypoints.cli.app.common_parent import _common_parent


def _build_parser() -> argparse.ArgumentParser:
    from didsemver.entrypoints.cli.commands import adopt_swarm, git_ops, governance, lifecycle, system

    common = _common_parent()
    p = argparse.ArgumentParser(
        prog="didsemver",
        description="DID-SemVer Evidence-Based Governance Compiler, Lifecycle Manager & Sovereign Git CLI",
        parents=[common],
    )
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {VERSION}")
    sub = p.add_subparsers(dest="cmd", required=True, metavar="<command>")

    governance.register_commands(sub, common)
    lifecycle.register_commands(sub, common)
    adopt_swarm.register_commands(sub, common)
    git_ops.register_commands(sub, common)
    system.register_commands(sub, common)
    return p
