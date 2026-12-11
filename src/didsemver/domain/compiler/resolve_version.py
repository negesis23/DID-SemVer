from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.domain.models import DidSemVer
from didsemver.domain.narrator import narrate_version


def resolve_version(project_root: Path, query: str) -> dict[str, Any]:
    q = query.strip().lstrip("v")
    gov_dir = project_root / ".agent-gov"
    lock_p = gov_dir / "MANIFEST.lock"
    if lock_p.is_file():
        try:
            lock = json.loads(lock_p.read_text(encoding="utf-8"))
            if q in (lock.get("short_version"), lock.get("gov_digest"), lock.get("version")):
                dv = DidSemVer.parse(lock["version"])
                snap = scan_governance(project_root)
                return {
                    "found": True,
                    "source": "MANIFEST.lock",
                    "short_version": lock.get("short_version"),
                    "gov_digest": lock.get("gov_digest"),
                    "vector": lock.get("version"),
                    "merkle_root": lock.get("merkle_root"),
                    "human_summary": lock.get("human_summary") or narrate_version(
                        dv,
                        snap=snap,
                        project_root=project_root,
                        mode="concise",
                    ),
                    "human_narrative": narrate_version(
                        dv, snap=snap, project_root=project_root, mode="narrative",
                    ),
                }
        except (json.JSONDecodeError, ValueError):
            pass
    lp = gov_dir / "VERSION_LEDGER.md"
    if lp.is_file():
        for blk in reversed(lp.read_text(encoding="utf-8").split("\n## ")):
            if q in blk and (mv := re.search(r"\*\*Vector\*\*:\s*`([^`]+)`", blk)):
                dv = DidSemVer.parse(mv.group(1))
                snap = scan_governance(project_root)
                return {
                    "found": True,
                    "source": "VERSION_LEDGER.md",
                    "short_version": dv.short_format(),
                    "gov_digest": dv.gov_digest(),
                    "vector": mv.group(1),
                    "human_summary": narrate_version(
                        dv, snap=snap, project_root=project_root, mode="concise",
                    ),
                    "human_narrative": narrate_version(
                        dv, snap=snap, project_root=project_root, mode="narrative",
                    ),
                }
    snap = scan_governance(project_root)
    if q in (snap.version.short_format(), snap.version.gov_digest(), snap.version.format()):
        return {
            "found": True,
            "source": "live_scan",
            "short_version": snap.version.short_format(),
            "gov_digest": snap.version.gov_digest(),
            "vector": snap.version.format(),
            "human_summary": narrate_version(
                snap.version, snap=snap, project_root=project_root, mode="concise",
            ),
            "human_narrative": narrate_version(
                snap.version, snap=snap, project_root=project_root, mode="narrative",
            ),
        }
    return {"found": False, "query": query, "error": "No matching Dual-Layer DID-SemVer found"}
