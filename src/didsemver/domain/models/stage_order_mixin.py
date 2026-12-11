from __future__ import annotations


class StageOrderMixin:
    """Behaviour mixin: `Stage.order`."""

    @property
    def order(self) -> int:
        return ["0x00-DRF", "0x01-PRT", "0x02-ALP", "0x03-BET", "0x04-RCD", "0x05-PRD"].index(self.value)
