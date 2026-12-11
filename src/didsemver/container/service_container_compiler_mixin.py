from __future__ import annotations

from typing import Any


class ServiceContainerCompilerMixin:
    """Behaviour mixin: `ServiceContainer.compiler`."""

    def compiler(self) -> Any:
        from didsemver.domain.compiler import compile_and_bump
        return compile_and_bump
