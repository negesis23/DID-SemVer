from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from didsemver.adapters.config import GovConfig, load_config


def scrub_secrets(text: str, project_root: Optional[Path] = None) -> str:
    cfg = load_config(project_root) if project_root is not None else GovConfig()
    out = text
    for rule in [*cfg.security.secret_patterns, *cfg.security.extra_secret_patterns]:
        if not rule.scrub:
            continue
        try:
            pat = re.compile(rule.pattern)
        except re.error:
            continue
        out = pat.sub("[REDACTED_SECRET]", out)
    return out
