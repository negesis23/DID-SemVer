from __future__ import annotations

import re

CONVENTIONAL_TYPES = frozenset({
    "feat", "fix", "sec", "perf", "refactor", "test",
    "docs", "build", "ci", "chore", "revert", "style", "release",
})

_HEADER_RE = re.compile(
    r"^(?P<type>[a-z][a-z0-9_-]*)(?:\((?P<scope>[a-zA-Z0-9_./-]+)\))?(?P<bang>!)?:\s+(?P<desc>.+)$"
)

_FOOTER_RE = re.compile(r"^(?P<key>BREAKING[ -]CHANGE|[A-Za-z0-9-]+)(?::\s+|\s+#)(?P<val>.+)$")
