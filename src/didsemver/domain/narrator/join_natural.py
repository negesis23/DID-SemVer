from __future__ import annotations

from typing import List


def join_natural(
    items: List[str],
    and_word: str = "and",
    max_inline: int = 2,
    additional_singular: str = "1 additional specification",
    additional_plural: str = "{count} additional specifications",
) -> str:
    clean = [x.strip() for x in items if x and x.strip()]
    if not clean:
        return ""
    if max_inline > 0 and len(clean) > max_inline:
        head = clean[:max_inline]
        rem = len(clean) - max_inline
        tail = additional_singular if rem == 1 else additional_plural.format(count=rem)
        shown = [*head, tail]
    else:
        shown = clean

    if len(shown) == 1:
        return shown[0]
    if len(shown) == 2:
        return f"{shown[0]} {and_word} {shown[1]}"
    return f"{', '.join(shown[:-1])}, {and_word} {shown[-1]}"
