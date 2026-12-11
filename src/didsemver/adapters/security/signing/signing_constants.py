from __future__ import annotations

import re

KEY_DIR_ENV = "DIDSEMVER_KEY_DIR"

_KEY_ID_RE = re.compile(r"^[0-9a-f]{16,64}$")
