from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from didsemver.adapters.config import GovConfig, load_config
from didsemver.domain.conventional.conventional_commit import ConventionalCommit
from didsemver.domain.conventional.conventional_constants import _FOOTER_RE, _HEADER_RE
from didsemver.domain.conventional.strip_comments_and_trailers import _strip_comments_and_trailers


def parse_conventional_commit(message: str, project_root: Optional[Path] = None) -> ConventionalCommit:
    cfg = load_config(project_root) if project_root is not None else GovConfig()
    allowed_types = frozenset([*cfg.git.conventional_types, *cfg.git.extra_conventional_types])
    max_chars = cfg.git.commit_header_max_chars

    lines = _strip_comments_and_trailers(message)
    if not lines:
        return ConventionalCommit(raw=message, valid=False, error="Empty commit message")

    header = lines[0].strip()
    m = _HEADER_RE.match(header)
    if not m:
        return ConventionalCommit(
            raw=message,
            valid=False,
            error=f"Header `{header[:60]}` does not match `<type>(<scope>)!: <description>`",
        )

    ctype = m.group("type")
    if ctype not in allowed_types:
        return ConventionalCommit(
            raw=message,
            valid=False,
            type=ctype,
            error=f"Unknown Conventional Commit type `{ctype}`. Allowed: {', '.join(sorted(allowed_types))}",
        )

    scope = m.group("scope") or ""
    bang = bool(m.group("bang"))
    desc = m.group("desc").strip()
    if len(desc) > max_chars:
        return ConventionalCommit(
            raw=message,
            valid=False,
            type=ctype,
            scope=scope,
            error=f"Commit summary exceeds {max_chars} characters",
        )

    body_lines: List[str] = []
    footers: Dict[str, str] = {}
    for ln in lines[1:]:
        fm = _FOOTER_RE.match(ln.strip())
        if fm:
            footers[fm.group("key")] = fm.group("val").strip()
        else:
            body_lines.append(ln)

    breaking = bang or ("BREAKING CHANGE" in footers) or ("BREAKING-CHANGE" in footers)
    return ConventionalCommit(
        raw=message,
        valid=True,
        type=ctype,
        scope=scope,
        breaking=breaking,
        description=desc,
        body="\n".join(body_lines).strip(),
        footers=footers,
    )
