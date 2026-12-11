from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple


def discover_feature_dirs(k3_dir: Path) -> Dict[str, Tuple[Path, List[Path]]]:
    """Recursively discover all feature/module nodes and their owned Markdown files under 03_DOMAIN_TOPOLOGY.

    Supports:
      - Flat top-level `FEAT_BILLING/`
      - Nested modules `platform/auth/oauth/` or `platform/auth/FEAT_OAUTH/`
      - Sub-features `FEAT_COMMERCE/FEAT_CHECKOUT/`
      - Nested subfolders inside a feature (e.g. `FEAT_BILLING/sub/EXTRA.md`)
    """
    if not k3_dir.is_dir():
        return {}

    # Identify feature root directories:
    # 1) Any directory containing SPECS.md (explicit feature/module root)
    # 2) Any top-level FEAT_* directory (even if SPECS.md was removed/custom)
    feature_roots: set[Path] = set()
    for md in sorted(k3_dir.rglob("*.md")):
        if md.relative_to(k3_dir).parts[:1] == ("archive",):
            continue
        if md.name == "SPECS.md":
            feature_roots.add(md.parent)
    for p in sorted(k3_dir.iterdir()):
        if p.is_dir() and p.name.startswith("FEAT_") and p.name != "archive":
            feature_roots.add(p)

    # Map every .md file to its nearest enclosing feature_root (or top-level folder if none)
    mapping: Dict[str, Tuple[Path, List[Path]]] = {}
    for fdir in sorted(feature_roots):
        key = fdir.relative_to(k3_dir).as_posix()
        mapping[key] = (fdir, [])

    for md in sorted(k3_dir.rglob("*.md")):
        rel_parts = md.relative_to(k3_dir).parts
        if rel_parts[:1] == ("archive",):
            continue
        owner: Optional[Path] = None
        cur = md.parent
        while cur != k3_dir and k3_dir in cur.parents:
            if cur in feature_roots:
                owner = cur
                break
            cur = cur.parent
        if owner is None and md.parent != k3_dir:
            # Fallback: any direct folder with .md files acts as a module even without SPECS.md
            owner = md.parent
            key = owner.relative_to(k3_dir).as_posix()
            if key not in mapping:
                mapping[key] = (owner, [])
        if owner is not None:
            key = owner.relative_to(k3_dir).as_posix()
            mapping[key][1].append(md)

    return dict(sorted(mapping.items()))
