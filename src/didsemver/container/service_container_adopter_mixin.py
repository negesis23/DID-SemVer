from __future__ import annotations

from typing import Any


class ServiceContainerAdopterMixin:
    """Behaviour mixin: `ServiceContainer.adopter`."""

    def adopter(self) -> Any:
        from didsemver.application.adopter import adopt_project
        return adopt_project
