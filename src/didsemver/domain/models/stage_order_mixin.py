from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from didsemver.domain.models.stage import Stage


class StageOrderMixin:
    """Behaviour mixin: `Stage.order`."""

    @property
    def order(self: Stage) -> int:  # type: ignore[misc]
        return ["0x00-DRF", "0x01-PRT", "0x02-ALP", "0x03-BET", "0x04-RCD", "0x05-PRD"].index(self.value)
