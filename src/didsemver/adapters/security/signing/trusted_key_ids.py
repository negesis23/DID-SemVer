from __future__ import annotations

from pathlib import Path
from typing import List

from didsemver.adapters.security.signing.trust_dir import trust_dir


def trusted_key_ids(project_root: Path) -> List[str]:
    td = trust_dir(project_root)
    return sorted(p.stem for p in td.glob("*.pub")) if td.is_dir() else []
