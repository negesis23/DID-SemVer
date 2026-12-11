from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from didsemver.adapters.analysis.scanner import scan_governance


def diff_governance(project_root: Path) -> Dict[str, Any]:
    snap = scan_governance(project_root)
    lock_p = project_root / ".agent-gov" / "MANIFEST.lock"
    if not lock_p.is_file():
        return {
            "manifest_present": False,
            "added_rules": sorted(snap.rules.keys()),
            "removed_rules": [],
            "modified_rules": [],
            "added_features": snap.features,
            "removed_features": [],
            "source_changed": True,
        }

    lock = json.loads(lock_p.read_text(encoding="utf-8"))
    prev_hashes: Dict[str, str] = lock.get("rule_hashes") or {}
    live_hashes: Dict[str, str] = {k: v.content_hash for k, v in snap.rules.items()}
    prev_feats = set(lock.get("features") or [])
    live_feats = set(snap.features)

    added = sorted(set(live_hashes) - set(prev_hashes))
    removed = sorted(set(prev_hashes) - set(live_hashes))
    modified = sorted(k for k in (set(live_hashes) & set(prev_hashes)) if live_hashes[k] != prev_hashes[k])

    return {
        "manifest_present": True,
        "manifest_version": lock.get("short_version", ""),
        "manifest_stage": lock.get("stage", ""),
        "added_rules": added,
        "removed_rules": removed,
        "modified_rules": modified,
        "added_features": sorted(live_feats - prev_feats),
        "removed_features": sorted(prev_feats - live_feats),
        "source_changed": lock.get("source_merkle", "") != snap.source_merkle,
        "merkle_changed": lock.get("merkle_root", "") != snap.merkle_root,
    }
