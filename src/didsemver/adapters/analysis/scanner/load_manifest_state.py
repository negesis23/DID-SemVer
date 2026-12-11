from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from didsemver.adapters.security.signing import verify_text
from didsemver.domain.models import ManifestModel


def _load_manifest_state(project_root: Path) -> tuple[str, Optional[ManifestModel]]:
    mp = project_root / ".agent-gov" / "MANIFEST.lock"
    if not mp.is_file():
        return "absent", None
    try:
        raw_obj = json.loads(mp.read_text(encoding="utf-8"))
        sig, kid = raw_obj.get("signature", ""), raw_obj.get("key_id", "")
        unsigned = {k: v for k, v in raw_obj.items() if k not in ("signature", "key_id")}
        canonical = json.dumps(unsigned, sort_keys=True)
        model = ManifestModel.model_validate(raw_obj)
        if not sig or not kid or not verify_text(project_root, canonical, kid, sig):
            return "tampered", None
        return "valid", model
    except Exception:
        return "tampered", None
