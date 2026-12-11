from __future__ import annotations

from dataclasses import dataclass


@dataclass
class HitBox:
    id: str
    kind: str
    x: int
    y: int
    w: int
    h: int
    title: str
    payload: dict[str, str]
