from __future__ import annotations

from pathlib import Path

from didsemver.domain.topology.assert_safe_feature_ref import _assert_safe_feature_ref
from didsemver.domain.topology.discover_feature_dirs import discover_feature_dirs
from didsemver.domain.topology.normalize_feature_input import normalize_feature_input


def resolve_feature_dir(k3_dir: Path, feature_ref: str) -> tuple[str, Path]:
    """Resolve a flat, nested, or leaf feature reference to (canonical_key, Path)."""
    safe_raw = _assert_safe_feature_ref(feature_ref)
    canonical, _ = normalize_feature_input(safe_raw)
    k3_resolved = k3_dir.resolve()
    direct = (k3_dir / canonical)
    if direct.is_dir() and k3_resolved in direct.resolve().parents:
        return canonical, direct

    raw_direct = (k3_dir / safe_raw) if safe_raw else direct
    if safe_raw and raw_direct.is_dir() and k3_resolved in raw_direct.resolve().parents:
        return raw_direct.relative_to(k3_dir).as_posix(), raw_direct

    discovered = discover_feature_dirs(k3_dir)
    if feature_ref in discovered:
        return feature_ref, discovered[feature_ref][0]
    if canonical in discovered:
        return canonical, discovered[canonical][0]

    # Match by leaf name if unambiguous
    needle = feature_ref.strip().lower().removeprefix("feat_")
    matches = [
        (k, d)
        for k, (d, _) in discovered.items()
        if Path(k).name.lower().removeprefix("feat_") == needle
    ]
    if len(matches) == 1:
        return matches[0]

    return canonical, direct
