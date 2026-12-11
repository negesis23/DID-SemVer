from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional, Tuple

from didsemver.adapters.analysis.ast_analyzer.code_finding import CodeFinding
from didsemver.adapters.config import GovConfig, load_config


def compile_secret_scan_patterns(
    project_root: Optional[Path] = None,
    extra_patterns: Optional[List[Tuple[str, re.Pattern[str]]]] = None,
) -> List[Tuple[str, re.Pattern[str]]]:
    cfg = load_config(project_root) if project_root is not None else GovConfig()
    compiled: List[Tuple[str, re.Pattern[str]]] = []
    for rule in [*cfg.security.secret_patterns, *cfg.security.extra_secret_patterns]:
        if not rule.scan:
            continue
        try:
            compiled.append((rule.name, re.compile(rule.pattern)))
        except re.error:
            continue
    if extra_patterns:
        compiled.extend(extra_patterns)
    return compiled


def scan_secrets(
    text: str,
    project_root: Optional[Path] = None,
    extra_patterns: Optional[List[Tuple[str, re.Pattern[str]]]] = None,
) -> List[CodeFinding]:
    patterns = compile_secret_scan_patterns(project_root=project_root, extra_patterns=extra_patterns)
    out: List[CodeFinding] = []
    for idx, line in enumerate(text.splitlines(), 1):
        for label, pat in patterns:
            if pat.search(line):
                out.append(CodeFinding(code="SECRET_LEAK", line=idx, message=f"Hardcoded {label} detected"))
    return out
