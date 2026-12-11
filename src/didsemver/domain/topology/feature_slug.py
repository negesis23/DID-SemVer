from __future__ import annotations

import re


def feature_slug(feature_key: str) -> str:
    """Convert a flat or nested feature key into a filesystem-safe uppercase slug."""
    cleaned = feature_key.strip().replace("\\", "/")
    parts = [p.removeprefix("FEAT_") for p in cleaned.split("/") if p]
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", "_".join(parts)).strip("_").upper()
    return slug or "CORE"
