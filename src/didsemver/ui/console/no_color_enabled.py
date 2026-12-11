from __future__ import annotations

import os


def no_color_enabled() -> bool:
    return "NO_COLOR" in os.environ or os.environ.get("TERM") == "dumb"
