from __future__ import annotations

from enum import StrEnum


class Category(StrEnum):
    K1_KERNEL = "01_META_KERNEL"
    K2_INVARIANT = "02_ARCH_INVARIANTS"
    K3_DOMAIN = "03_DOMAIN_TOPOLOGY"

    @property
    def dir_name(self) -> str:
        return self.value
