from __future__ import annotations

from typing import List, Optional

from pygments.lexer import Lexer

from didsemver.adapters.analysis.lang_detector.lang_detector_constants import UNIVERSAL_SYMBOL_RE


def extract_universal_symbols(raw: str, lexer: Optional[Lexer] = None) -> List[str]:
    """Extract function/class/struct/module symbols via Pygments tokens + universal regex fallback."""
    symbols: List[str] = []
    seen: set[str] = set()

    if lexer is not None:
        from pygments.token import Name
        for ttype, val in lexer.get_tokens(raw):
            if ttype in (Name.Function, Name.Class, Name.Namespace):
                s = val.strip()
                if s and len(s) > 1 and s not in seen:
                    seen.add(s)
                    symbols.append(s)

    for m in UNIVERSAL_SYMBOL_RE.finditer(raw):
        s = m.group(1).strip()
        if s and len(s) > 1 and s not in seen:
            seen.add(s)
            symbols.append(s)

    return symbols
