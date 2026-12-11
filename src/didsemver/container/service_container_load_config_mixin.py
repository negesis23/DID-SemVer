from __future__ import annotations

from typing import Any


class ServiceContainerLoadConfigMixin:
    """Behaviour mixin: `ServiceContainer.load_config`."""

    def load_config(self) -> Any:
        from didsemver.adapters.config import load_config
        return load_config(self.project_root)
