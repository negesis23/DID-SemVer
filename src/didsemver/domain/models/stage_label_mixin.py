from __future__ import annotations


class StageLabelMixin:
    """Behaviour mixin: `Stage.label`."""

    @property
    def label(self) -> str:
        return {
            "0x00-DRF": "Draft", "0x01-PRT": "Prototype", "0x02-ALP": "Alpha",
            "0x03-BET": "Beta", "0x04-RCD": "Release Candidate", "0x05-PRD": "Production Immutable",
        }[self.value]
