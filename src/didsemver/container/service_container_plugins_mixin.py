from __future__ import annotations

from typing import Any


class ServiceContainerPluginsMixin:
    """Behaviour mixin: `ServiceContainer.plugins`."""

    def plugins(self) -> Any:
        from didsemver.adapters.plugins.registry import discover_plugins
        return discover_plugins()
