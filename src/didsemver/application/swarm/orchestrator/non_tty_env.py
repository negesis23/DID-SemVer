from __future__ import annotations

import os


def _non_tty_env() -> dict[str, str]:
    env = dict(os.environ)
    env["TERM"] = "dumb"
    env["NO_COLOR"] = "1"
    env["FORCE_COLOR"] = "0"
    env["CLICOLOR"] = "0"
    env["CI"] = "1"
    env.pop("COLORTERM", None)
    return env
