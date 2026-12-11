from __future__ import annotations

import re

_SHELL_META_RE = re.compile(r"[;&|`$><\n\r]")

_DISALLOWED_INLINE_FLAGS = {"-c", "-e", "--eval"}
