from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from didsemver.domain.models.stage import Stage


class StageFromCodeMixin:
    """Behaviour mixin: `Stage.from_code`."""

    @classmethod
    def from_code(cls: type[Stage], code: str) -> Stage:  # type: ignore[misc]
        for s in cls:
            if s.value == code:
                return s
        raise ValueError(f"Unknown DID-SemVer stage: {code}")
