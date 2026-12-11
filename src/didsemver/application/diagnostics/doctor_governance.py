from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.security.hasher import compute_source_merkle
from didsemver.application.generator import _load_features_meta, _save_features_meta
from didsemver.domain.topology import discover_feature_dirs, resolve_feature_dir


def doctor_governance(
    project_root: Path,
    fix: bool = False,
    reset_baseline_feature: str | None = None,
) -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    repaired: list[str] = []
    gov_dir = project_root / ".agent-gov"

    if not gov_dir.is_dir():
        return {
            "healthy": False,
            "issues": [{
                "code": "GOV_MISSING",
                "message": ".agent-gov directory not found; run `didsemver init`",
            }],
            "repaired": [],
        }

    meta = _load_features_meta(project_root)
    k3_dir = gov_dir / "03_DOMAIN_TOPOLOGY"
    existing_dirs = set(discover_feature_dirs(k3_dir).keys()) if k3_dir.is_dir() else set()

    # 1. Orphan features.json entries
    orphans = [
        k for k, v in meta.items()
        if k not in existing_dirs and v.get("status", "active") != "archived"
    ]
    for orp in orphans:
        issues.append({
            "code": "ORPHAN_FEATURE_META",
            "message": f"`{orp}` in features.json has no directory in 03_DOMAIN_TOPOLOGY",
        })
        if fix:
            meta.pop(orp, None)
            repaired.append(f"Removed orphan `{orp}` from features.json")

    # 2. Reset baseline for retroactive onboarding
    if reset_baseline_feature:
        feat, fdir = resolve_feature_dir(k3_dir, reset_baseline_feature)
        if feat in existing_dirs or fdir.is_dir():
            cfg = load_config(project_root)
            cur = meta.get(feat, {})
            cur["baseline_source_merkle"] = compute_source_merkle(project_root, cfg)
            cur.setdefault("status", "active")
            meta[feat] = cur
            repaired.append(f"Reset baseline_source_merkle for `{feat}`")
        else:
            issues.append({
                "code": "FEATURE_NOT_FOUND",
                "message": f"Cannot reset baseline: `{feat}` not found",
            })

    if (fix and orphans) or reset_baseline_feature:
        _save_features_meta(project_root, meta)

    # 3. Scan governance issues
    snap = scan_governance(project_root)
    for v in snap.violations:
        issues.append({"code": v.code, "message": f"[{v.gate}] {v.message}"})

    # 4. Check keys & git hooks
    trust_pubs = list((gov_dir / "trust").glob("*.pub")) if (gov_dir / "trust").is_dir() else []
    if not trust_pubs and not (gov_dir / ".keys" / "ed25519.pub").is_file():
        issues.append({
            "code": "KEYS_MISSING",
            "message": "Ed25519 public key missing; run `didsemver keys init`",
        })
    if (project_root / ".git").is_dir() and not (project_root / ".git" / "hooks" / "commit-msg").is_file():
        issues.append({
            "code": "GIT_HOOKS_MISSING",
            "message": "Git hooks not installed; run `didsemver git hooks`",
        })

    return {
        "healthy": len(issues) == 0,
        "issues_count": len(issues),
        "issues": issues,
        "repaired": repaired,
    }
