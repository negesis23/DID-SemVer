from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from didsemver.adapters.config import load_config

if TYPE_CHECKING:
    from didsemver.domain.models import GovernanceSnapshot, RuleNode


def _norm_path(raw: str) -> str:
    return raw.strip().replace("\\", "/").lstrip("./")


def _detect_changed_files(project_root: Path, timeout_s: int) -> list[str]:
    if not (project_root / ".git").is_dir():
        return []
    p = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        cwd=str(project_root),
        text=True,
        capture_output=True,
        timeout=timeout_s,
    )
    files = [_norm_path(line) for line in (p.stdout or "").splitlines() if line.strip()]
    if files:
        return files
    st = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(project_root),
        text=True,
        capture_output=True,
        timeout=timeout_s,
    )
    out: list[str] = []
    for line in (st.stdout or "").splitlines():
        if len(line) >= 4:
            path_part = line[3:].strip().split(" -> ")[-1]
            if path_part:
                out.append(_norm_path(path_part))
    return out


def _is_doc_file(path: str) -> bool:
    low = path.lower()
    return low.endswith(".md") or low.startswith("docs/")


def _is_test_file(
    path: str,
    test_dirs: list[str],
    test_substrings: list[str],
    test_camel_suffixes: list[str],
) -> bool:
    p = Path(path)
    low_dirs = {d.lower() for d in test_dirs}
    if any(part.lower() in low_dirs for part in p.parts[:-1]):
        return True
    name_low = p.name.lower()
    if any(pat.lower() in name_low for pat in test_substrings):
        return True
    return any(p.stem.endswith(suf) for suf in test_camel_suffixes)


def _format_scope(features: list[str], commit_type: str) -> str:
    if not features:
        return "docs" if commit_type == "docs" else "didsemver"
    if len(features) > 2:
        return "multi"
    cleaned = [f[5:].lower() if f.upper().startswith("FEAT_") else f.lower() for f in features]
    joined = ",".join(cleaned)
    return joined if len(joined) <= 24 else "multi"


def _imperative_desc(title: str) -> str:
    s = title.strip().rstrip(".")
    if len(s) >= 2 and s[0].isupper() and s[1].islower():
        return s[0].lower() + s[1:]
    return s


def synthesize_commit_message(
    project_root: Path,
    snap: GovernanceSnapshot | None = None,
    staged_files: list[str] | None = None,
) -> str:
    cfg = load_config(project_root)
    if snap is None:
        from didsemver.adapters.analysis.scanner import scan_governance
        snap = scan_governance(project_root)

    changed = [_norm_path(f) for f in staged_files] if staged_files is not None else _detect_changed_files(
        project_root,
        cfg.git.command_timeout_s,
    )
    changed_set = set(changed)

    matched_rules: list[RuleNode] = []
    for rule in snap.rules.values():
        bound = {_norm_path(p) for p in (rule.spec.impl.files + rule.spec.impl.tests) if p}
        if bound & changed_set:
            matched_rules.append(rule)

    if matched_rules:
        primary = matched_rules[0]
        raw_type = (primary.semantic_label or "feat").strip().lower()
        allowed_types = set(cfg.git.conventional_types) | set(cfg.git.extra_conventional_types)
        commit_type = raw_type if raw_type in allowed_types else "feat"
        features = sorted({r.feature for r in matched_rules if r.feature})
        scope = _format_scope(features, commit_type)
        desc = _imperative_desc(primary.title) or "governed update"
    elif changed and all(_is_doc_file(f) for f in changed):
        commit_type = "docs"
        scope = "docs"
        desc = (
            f"update {Path(changed[0]).name}"
            if len(changed) == 1
            else f"update {len(changed)} documentation files"
        )
    elif changed and all(
        _is_test_file(
            f,
            cfg.analysis.test_dirs,
            cfg.analysis.test_substrings,
            cfg.analysis.test_camel_suffixes,
        )
        for f in changed
    ):
        commit_type = "test"
        scope = "tests"
        desc = f"update {Path(changed[0]).name}" if len(changed) == 1 else f"update {len(changed)} test files"
    elif changed:
        commit_type = "chore"
        scope = "didsemver"
        desc = (
            f"update {Path(changed[0]).name}"
            if len(changed) == 1
            else f"update {len(changed)} governed files"
        )
    else:
        commit_type = "chore"
        scope = "didsemver"
        desc = "governed workspace update"

    prefix = f"{commit_type}({scope}): "
    max_chars = cfg.git.commit_header_max_chars
    avail = max(12, max_chars - len(prefix))
    if len(desc) > avail:
        desc = desc[: max(1, avail - 3)].rstrip() + "..."
    return f"{prefix}{desc}"
