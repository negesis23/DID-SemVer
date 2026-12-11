from __future__ import annotations

from didsemver.domain.topology import normalize_feature_input


def _norm_feat(feature_name: str) -> tuple[str, str]:
    return normalize_feature_input(feature_name)
