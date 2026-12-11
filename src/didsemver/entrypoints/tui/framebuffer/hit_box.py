from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class HitBox:
    id: str
    kind: str
    x: int
    y: int
    w: int
    h: int
    title: str
    payload: Dict[str, str]
