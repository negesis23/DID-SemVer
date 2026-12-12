from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from didsemver.domain.models.stage import Stage


class StageLabelMixin:
    """Behaviour mixin: `Stage.label`."""

    @property
    def label(self: Stage) -> str:  # type: ignore[misc]
        return {
            "0x00-DRF": "Draft", "0x01-PRT": "Prototype", "0x02-ALP": "Alpha",
            "0x03-BET": "Beta", "0x04-RCD": "Release Candidate", "0x05-PRD": "Production Immutable",
        }[self.value]
