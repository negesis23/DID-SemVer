from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class AnalyzerPort(Protocol):
    """Static AST / Lexer & Merkle source analysis boundary."""

    def analyze_file(self, path: Path) -> Any: ...
    def compute_merkle(self, project_root: Path, cfg: Any) -> str: ...
