from __future__ import annotations

import os
from pathlib import Path

from didsemver.adapters.security.signing.signing_constants import KEY_DIR_ENV


def key_dir() -> Path:
    override = os.environ.get(KEY_DIR_ENV)
    if override:
        return Path(override)
    return Path.home() / ".local" / "share" / "didsemver" / "keys"
