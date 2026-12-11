from __future__ import annotations

import re

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

RULE_HEADING_RE = re.compile(r"^\[RULE:\s*([A-Z0-9_.\-]+)\]\s*(.*)$")

CHECKBOX_RE = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s+", re.MULTILINE)
