from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from didsemver.application.generator.load_features_meta import _load_features_meta
from didsemver.application.generator.save_features_meta import _save_features_meta


def _record_feature_baseline(
    project_root: Path,
    feat_name: str,
    source_merkle: str,
    force: bool = False,
) -> None:
    data = _load_features_meta(project_root)
    if feat_name not in data or force:
        prev = data.get(feat_name, {})
        data[feat_name] = {
            "status": prev.get("status", "active"),
            "baseline_source_merkle": source_merkle,
            "created_at": prev.get("created_at", datetime.now(UTC).isoformat()),
        }
        _save_features_meta(project_root, data)
