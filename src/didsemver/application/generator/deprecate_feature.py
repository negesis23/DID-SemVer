from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from didsemver.application.generator.load_features_meta import _load_features_meta
from didsemver.application.generator.save_features_meta import _save_features_meta
from didsemver.domain.models import Category
from didsemver.domain.topology import resolve_feature_dir


def deprecate_feature(project_root: Path, feature_name: str) -> dict[str, Any]:
    try:
        feat, fdir = resolve_feature_dir(
            project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name, feature_name,
        )
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    if not fdir.is_dir():
        return {"ok": False, "error": f"Feature `{feat}` not found"}
    meta = _load_features_meta(project_root)
    cur = meta.get(feat, {})
    cur["status"] = "deprecated"
    cur["deprecated_at"] = datetime.now(UTC).isoformat()
    meta[feat] = cur
    _save_features_meta(project_root, meta)
    return {"ok": True, "feature": feat, "status": "deprecated"}
