from __future__ import annotations

from typing import Any, Dict, Protocol, runtime_checkable


@runtime_checkable
class PluginProtocol(Protocol):
    def register(self, registry: Dict[str, Any]) -> None: ...
