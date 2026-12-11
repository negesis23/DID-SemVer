from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class LedgerPort(Protocol):
    """Tamper-evident audit ledger & telemetry boundary."""

    def verify_chain(self, project_root: Path) -> list[str]: ...
    def record_telemetry(
        self,
        project_root: Path,
        event: str,
        actor: str,
        payload: dict[str, Any],
        semver: str = "",
    ) -> None: ...
