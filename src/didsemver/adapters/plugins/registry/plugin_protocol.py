from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class PluginProtocol(Protocol):
    def register(self, registry: dict[str, Any]) -> None: ...
