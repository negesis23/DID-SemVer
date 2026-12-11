from __future__ import annotations

import ast
import hashlib
import re
from pathlib import Path

from pygments.token import Comment, Text

from didsemver.adapters.analysis.lang_detector import resolve_lexer
from didsemver.adapters.security.hasher.hasher_constants import _GENERIC_COMMENT_RE


def hash_source_file(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix in (".py", ".pyi"):
        try:
            return hashlib.sha256(ast.dump(ast.parse(raw)).encode("utf-8")).hexdigest()[:16]
        except SyntaxError:
            pass
    lexer, _ = resolve_lexer(path, raw)
    if lexer is not None:
        toks = "|".join(
            f"{t}:{v.strip()}"
            for t, v in lexer.get_tokens(raw)
            if t not in Comment and not (t in Text and not v.strip())
        )
        return hashlib.sha256(toks.encode("utf-8")).hexdigest()[:16]
    # Unknown language fallback: strip generic comments & normalize whitespace
    stripped = re.sub(r"\s+", " ", _GENERIC_COMMENT_RE.sub("", raw)).strip()
    return hashlib.sha256(stripped.encode("utf-8")).hexdigest()[:16]
