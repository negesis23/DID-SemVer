from __future__ import annotations

import hashlib
from typing import Dict


def compute_merkle_root(rule_hashes: Dict[str, str], source_merkle: str) -> str:
    joined = "\n".join(f"{k}:{v}" for k, v in sorted(rule_hashes.items())) + f"\n__SRC__:{source_merkle}"
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()
