from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from didsemver.adapters.config import load_config, load_profiles
from didsemver.application.generator.load_features_meta import _load_features_meta
from didsemver.domain.models import Category
from didsemver.domain.parser import parse_governance_markdown
from didsemver.domain.topology import discover_feature_dirs


def list_features(project_root: Path) -> List[Dict[str, Any]]:
    k3_dir = project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name
    meta = _load_features_meta(project_root)
    cfg = load_config(project_root)
    prof = load_profiles().get(cfg.profile) or load_profiles()["generic"]
    results: List[Dict[str, Any]] = []
    if not k3_dir.is_dir():
        return results
    for fkey, (fdir, md_files) in discover_feature_dirs(k3_dir).items():
        rules_count = 0
        bound_files = 0
        for md_p in md_files:
            r, _ = parse_governance_markdown(md_p, Category.K3_DOMAIN, feature=fkey)
            rules_count += len(r)
            bound_files += sum(len(node.spec.impl.files) for node in r.values())
        missing = [req for req in prof.required_files if not (fdir / req).is_file()]
        fmeta = meta.get(fkey, {})
        results.append({
            "feature": fkey,
            "status": fmeta.get("status", "active"),
            "rules_count": rules_count,
            "bound_impl_files": bound_files,
            "missing_files": missing,
            "created_at": fmeta.get("created_at", ""),
        })
    return results
