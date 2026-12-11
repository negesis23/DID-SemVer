from __future__ import annotations

import json
import sys

from didsemver import __version__ as VERSION
from didsemver.entrypoints.cli.app.build_parser import _build_parser
from didsemver.entrypoints.cli.app.dispatch import _dispatch
from didsemver.entrypoints.cli.app.install_signal_handlers import _install_signal_handlers


def main(argv: list[str] | None = None) -> int:
    _install_signal_handlers()
    # Fast-path --version / -V before loading subcommand modules (<20ms startup)
    raw_argv = argv if argv is not None else sys.argv[1:]
    if raw_argv in (["--version"], ["-V"]):
        sys.stdout.write(f"didsemver {VERSION}\n")
        return 0

    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _dispatch(args)
    except SystemExit:
        raise
    except Exception as exc:
        code = getattr(exc, "error_code", "ERR_RUNTIME")
        hint = getattr(exc, "remediation_hint", "")
        exit_code = int(getattr(exc, "exit_code", 1))
        if getattr(args, "json", False):
            sys.stdout.write(json.dumps(
                {"ok": False, "code": code, "error": str(exc), "hint": hint},
                indent=2,
            ) + "\n")
        else:
            sys.stderr.write(f"Error [{code}]: {exc}\n" + (f"Hint: {hint}\n" if hint else ""))
        return exit_code
