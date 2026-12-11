from __future__ import annotations

from typing import Any


class ServiceContainerValidatorMixin:
    """Behaviour mixin: `ServiceContainer.validator`."""

    def validator(self) -> Any:
        from didsemver.domain.compiler import validate_governance
        return validate_governance
