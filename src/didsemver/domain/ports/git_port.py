from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class GitPort(Protocol):
    """Version control operations boundary."""

    def status(self, project_root: Path) -> dict[str, Any]: ...
    def commit(self, project_root: Path, message: str, **kwargs: Any) -> dict[str, Any]: ...
    def tag(self, project_root: Path, tag_name: str, **kwargs: Any) -> dict[str, Any]: ...
