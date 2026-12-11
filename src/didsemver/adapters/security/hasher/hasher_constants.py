from __future__ import annotations

import re

_GENERIC_COMMENT_RE = re.compile(r"(?m)(?://.*$|#.*$|/\*[\s\S]*?\*/)")
