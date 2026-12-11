from __future__ import annotations

from typing import Dict

import yaml

from didsemver.adapters.config.config_constants import DATA_DIR
from didsemver.adapters.config.profile_spec import ProfileSpec


def load_profiles() -> Dict[str, ProfileSpec]:
    raw = yaml.safe_load(DATA_DIR.joinpath("profiles.yaml").read_text(encoding="utf-8")) or {}
    return {k: ProfileSpec.model_validate(v) for k, v in raw.items()}
