from __future__ import annotations

import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from didsemver.application.generator.load_features_meta import _load_features_meta
from didsemver.application.generator.save_features_meta import _save_features_meta
from didsemver.domain.models import Category
from didsemver.domain.parser import parse_governance_markdown
from didsemver.domain.topology import discover_feature_dirs, resolve_feature_dir


def remove_feature(
    project_root: Path,
    feature_name: str,
    archive: bool = True,
    force: bool = False,
) -> dict[str, Any]:
    k3_dir = project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name
    try:
        feat, fdir = resolve_feature_dir(k3_dir, feature_name)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    if not fdir.is_dir():
        return {"ok": False, "error": f"Feature `{feat}` not found"}

    # Check reverse dependencies from other features
    own_ids: set[str] = set()
    for md_p in fdir.rglob("*.md"):
        r, _ = parse_governance_markdown(md_p, Category.K3_DOMAIN, feature=feat)
        own_ids.update(r.keys())

    dependents: list[str] = []
    if own_ids and k3_dir.is_dir():
        for other_key, (_odir, md_files) in discover_feature_dirs(k3_dir).items():
            if other_key == feat:
                continue
            for md_p in md_files:
                r, _ = parse_governance_markdown(md_p, Category.K3_DOMAIN, feature=other_key)
                for rid, node in r.items():
                    if any(d in own_ids for d in node.spec.depends):
                        dependents.append(f"{other_key}:{rid}")
    if dependents and not force:
        return {
            "ok": False,
            "error": f"Blocked: rules {dependents} depend on `{feat}` (pass --force to override)",
        }

    meta = _load_features_meta(project_root)
    if archive:
        arch_dir = project_root / ".agent-gov" / "archive" / feat
        arch_dir.parent.mkdir(parents=True, exist_ok=True)
        if arch_dir.exists():
            shutil.rmtree(arch_dir)
        shutil.move(str(fdir), str(arch_dir))
        # Clean up empty parent directories left under 03_DOMAIN_TOPOLOGY
        cur_p = fdir.parent
        while cur_p != k3_dir and k3_dir in cur_p.parents:
            try:
                if not any(cur_p.iterdir()):
                    cur_p.rmdir()
                    cur_p = cur_p.parent
                else:
                    break
            except OSError:
                break
        cur = meta.get(feat, {})
        cur["status"] = "archived"
        cur["archived_at"] = datetime.now(UTC).isoformat()
        meta[feat] = cur
        _save_features_meta(project_root, meta)
        return {"ok": True, "feature": feat, "action": "archived", "archive_path": str(arch_dir)}

    shutil.rmtree(fdir)
    meta.pop(feat, None)
    _save_features_meta(project_root, meta)
    return {"ok": True, "feature": feat, "action": "purged"}
