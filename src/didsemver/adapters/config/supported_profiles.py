from __future__ import annotations

from didsemver.adapters.config.load_profiles import load_profiles


def supported_profiles() -> list[str]:
    return sorted(load_profiles().keys())
