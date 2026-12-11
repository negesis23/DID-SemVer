from __future__ import annotations


class StageCodeMixin:
    """Behaviour mixin: `Stage.code`."""

    @property
    def code(self) -> str:
        return self.value
