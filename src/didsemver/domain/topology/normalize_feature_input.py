from __future__ import annotations

import re
from typing import Tuple

from didsemver.domain.topology.assert_safe_feature_ref import _assert_safe_feature_ref


def normalize_feature_input(feature_ref: str) -> Tuple[str, str]:
    """Normalize a flat or nested feature reference into (canonical_key, short_prefix_base).

    Examples:
      'BILLING' -> ('FEAT_BILLING', 'BILLING')
      'FEAT_BILLING' -> ('FEAT_BILLING', 'BILLING')
      'platform/auth' -> ('platform/auth', 'AUTH')
      'platform/auth/FEAT_OAUTH' -> ('platform/auth/FEAT_OAUTH', 'OAUTH')
    """
    raw = _assert_safe_feature_ref(feature_ref)
    if not raw:
        return "FEAT_CORE", "CORE"
    if "/" not in raw:
        clean = re.sub(r"[^A-Za-z0-9_]+", "_", raw).upper().removeprefix("FEAT_")
        return f"FEAT_{clean}", clean or "CORE"

    parts = [re.sub(r"[^A-Za-z0-9_.-]+", "_", p).strip("_") for p in raw.split("/") if p.strip()]
    canonical = "/".join(parts)
    leaf = parts[-1].upper().removeprefix("FEAT_")
    leaf_clean = re.sub(r"[^A-Za-z0-9_]+", "_", leaf) or "CORE"
    return canonical, leaf_clean
