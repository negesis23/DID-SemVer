from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from didsemver.container.service_container import ServiceContainer


class ServiceContainerLoadConfigMixin:
    """Behaviour mixin: `ServiceContainer.load_config`."""

    def load_config(self: ServiceContainer) -> Any:  # type: ignore[misc]
        from didsemver.adapters.config import load_config
        return load_config(self.project_root)
