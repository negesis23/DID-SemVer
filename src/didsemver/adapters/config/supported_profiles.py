from __future__ import annotations

from typing import List

from didsemver.adapters.config.load_profiles import load_profiles


def supported_profiles() -> List[str]:
    return sorted(load_profiles().keys())
