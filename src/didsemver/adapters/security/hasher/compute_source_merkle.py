from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict

from didsemver.adapters.config import GovConfig
from didsemver.adapters.security.hasher.hash_source_file import hash_source_file
from didsemver.adapters.security.hasher.iter_source_files import iter_source_files


def compute_source_merkle(project_root: Path, cfg: GovConfig) -> str:
    hashes: Dict[str, str] = {}
    for p in iter_source_files(project_root, cfg):
        rel = p.relative_to(project_root).as_posix()
        hashes[rel] = hash_source_file(p)
    joined = "\n".join(f"{k}:{v}" for k, v in sorted(hashes.items()))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()
