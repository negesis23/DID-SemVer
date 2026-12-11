from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict

from didsemver.domain.models import Category
from didsemver.domain.parser import parse_governance_markdown
from didsemver.domain.topology import discover_feature_dirs


def _unique_prefix(project_root: Path, feat_name: str, clean: str) -> str:
    base = clean[:4] or "FEAT"
    k3_dir = project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name
    if not k3_dir.is_dir():
        return base
    used_prefixes: Dict[str, str] = {}
    for fkey, (_fdir, md_files) in discover_feature_dirs(k3_dir).items():
        if fkey == feat_name:
            continue
        for md_p in md_files:
            rules, _ = parse_governance_markdown(md_p, Category.K3_DOMAIN, feature=fkey)
            for rid in rules:
                used_prefixes[rid.split("-")[0]] = fkey
    if base not in used_prefixes:
        return base
    digest = hashlib.sha256(clean.encode("utf-8")).hexdigest()[:2].upper()
    candidate = f"{clean[:2]}{digest}"
    if candidate not in used_prefixes:
        return candidate
    return f"{clean[:2]}{hashlib.sha256(feat_name.encode('utf-8')).hexdigest()[:4].upper()}"
