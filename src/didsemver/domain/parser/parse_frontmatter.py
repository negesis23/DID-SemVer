from __future__ import annotations

from typing import Any, Dict, Tuple

import yaml

from didsemver.domain.parser.parser_constants import FRONTMATTER_RE


def parse_frontmatter(text: str) -> Tuple[Dict[str, Any], str]:
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    loaded = yaml.safe_load(m.group(1))
    return (loaded if isinstance(loaded, dict) else {}), text[m.end() :]
