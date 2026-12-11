from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.lang_detector.is_binary_file import is_binary_file
from didsemver.adapters.analysis.lang_detector.lang_detector_constants import CODE_SYNTAX_SIGNAL_RE
from didsemver.adapters.analysis.lang_detector.resolve_lexer import resolve_lexer
from didsemver.adapters.config import load_config


def is_source_code_file(
    path: Path,
    ignore_dirs: set[str] | frozenset[str],
    project_root: Path,
    max_bytes: int | None = None,
    sniff_bytes: int | None = None,
) -> bool:
    if path.is_symlink() or not path.is_file():
        return False
    cfg = load_config(project_root)
    eff_max_bytes = max_bytes if max_bytes is not None else cfg.max_file_bytes
    eff_sniff = sniff_bytes if sniff_bytes is not None else cfg.analysis.binary_sniff_bytes
    non_source_exts = frozenset(e.lower() for e in [
        *cfg.analysis.non_source_exts,
        *cfg.analysis.extra_non_source_exts,
    ])
    non_code_lexers = frozenset(lex.lower() for lex in cfg.analysis.non_code_lexer_names)
    source_dir_hints = frozenset(h.lower() for h in cfg.analysis.source_dir_hints)

    try:
        rel_parts = path.relative_to(project_root).parts
    except ValueError:
        rel_parts = path.parts
    if any(part in ignore_dirs or part.startswith(".") for part in rel_parts):
        return False
    try:
        size = path.stat().st_size
    except OSError:
        return False
    if size == 0 or size > eff_max_bytes:
        return False

    name_lower = path.name.lower()
    if name_lower.endswith(".feature"):
        return True
    if path.suffix.lower() in non_source_exts or any(name_lower.endswith(s) for s in (
        ".min.js",
        ".min.css",
        ".d.ts",
    )):
        return False
    if is_binary_file(path, sniff_bytes=eff_sniff):
        return False

    try:
        raw = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    if not raw.strip():
        return False

    lexer, lang = resolve_lexer(path, raw, sniff_bytes=eff_sniff)
    if lexer is not None:
        if lang in non_code_lexers:
            return False
        return True

    if raw.lstrip().startswith("#!"):
        return True
    if any(p.lower() in source_dir_hints for p in rel_parts[:-1]):
        return bool(CODE_SYNTAX_SIGNAL_RE.search(raw[:eff_sniff]))
    return bool(CODE_SYNTAX_SIGNAL_RE.search(raw[:eff_sniff]))
