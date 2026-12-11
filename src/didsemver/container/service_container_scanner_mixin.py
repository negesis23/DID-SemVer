from __future__ import annotations

from typing import Any


class ServiceContainerScannerMixin:
    """Behaviour mixin: `ServiceContainer.scanner`."""

    def scanner(self) -> Any:
        from didsemver.adapters.analysis.scanner import scan_governance
        return scan_governance
