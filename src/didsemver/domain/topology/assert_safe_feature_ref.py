from __future__ import annotations


def _assert_safe_feature_ref(feature_ref: str) -> str:
    if "\x00" in feature_ref:
        raise ValueError("Feature reference contains null byte")
    raw = feature_ref.strip().replace("\\", "/")
    if raw.startswith("/") or (len(raw) >= 2 and raw[1] == ":"):
        raise ValueError(f"Absolute feature path is not allowed: {feature_ref}")
    segs = [s for s in raw.split("/") if s]
    if any(s in (".", "..") for s in segs):
        raise ValueError(f"Path traversal segment not allowed in feature reference: {feature_ref}")
    return "/".join(segs)
