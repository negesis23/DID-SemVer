from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

from pygments.lexer import Lexer
from pygments.lexers import get_lexer_for_filename, guess_lexer
from pygments.util import ClassNotFound


def resolve_lexer(path: Path, raw: str, sniff_bytes: int = 4096) -> Tuple[Optional[Lexer], str]:
    try:
        lexer = get_lexer_for_filename(path.name, stripall=False)
        return lexer, lexer.name.lower()
    except ClassNotFound:
        pass

    first_line = raw.splitlines()[0] if raw else ""
    if first_line.startswith("#!"):
        try:
            lexer = guess_lexer(raw[:sniff_bytes])
            return lexer, lexer.name.lower()
        except ClassNotFound:
            pass

    ext = path.suffix.lower()
    return None, f"unknown({ext or 'noext'})"
