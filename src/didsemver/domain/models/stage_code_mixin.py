from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from didsemver.domain.models.stage import Stage


class StageCodeMixin:
    """Behaviour mixin: `Stage.code`."""

    @property
    def code(self: Stage) -> str:  # type: ignore[misc]
        return self.value
