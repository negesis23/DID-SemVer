from __future__ import annotations

from pathlib import Path

from didsemver.domain.gates.load_feature_meta import _load_feature_meta


def _inactive_features(root: Path) -> set[str]:
    meta = _load_feature_meta(root)
    return {
        k for k, v in meta.items()
        if isinstance(v, dict) and v.get("status", "active") in ("deprecated", "archived")
    }
