from __future__ import annotations

import hashlib
from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.application.swarm.orchestrator.subagent_capsule import SubagentCapsule
from didsemver.domain.models import Category
from didsemver.domain.topology import feature_slug, resolve_feature_dir


def build_isolated_capsule(
    project_root: Path,
    feature: str,
    role: str = "feature-implementer",
) -> SubagentCapsule:
    snap = scan_governance(project_root)
    feat_name, feat_dir = resolve_feature_dir(project_root / ".agent-gov" / Category.K3_DOMAIN.value, feature)
    scoped, cited, deps = [], [], set()
    for r in snap.rules.values():
        if r.category == Category.K1_KERNEL:
            cited.append(r.rule_id)
            scoped.append(r.file_path)
        elif r.category == Category.K3_DOMAIN and (
            r.feature == feat_name or Path(r.file_path).resolve().is_relative_to(feat_dir.resolve())
        ):
            cited.append(r.rule_id)
            deps.update(r.spec.depends)
            scoped.append(r.file_path)
    for r in snap.rules.values():
        if r.category == Category.K2_INVARIANT and (r.rule_id in deps or not deps):
            cited.append(r.rule_id)
            scoped.append(r.file_path)

    scoped_unique = sorted(set(scoped))
    chunks = [
        f"=== {Path(f).relative_to(project_root)} ===\n{Path(f).read_text(encoding='utf-8')}"
        for f in scoped_unique
        if Path(f).exists()
    ]
    chash = hashlib.sha256("\n\n".join(chunks).encode("utf-8")).hexdigest()[:12]
    sid = f"SUB-{feature_slug(feat_name)}-{role.split('-')[0][:3].upper()}-{chash[:6]}"
    hdr = (
        f"[ISOLATED SUBAGENT: {sid} | ROLE: {role} | "
        f"SEMVER: v{snap.version.short_format()} ({snap.version.format()})]"
    )
    prompt = hdr + "\n\n" + "\n\n".join(chunks)
    return SubagentCapsule(
        subagent_id=sid, feature=feat_name, role=role, semver=snap.version.format(),
        short_version=snap.version.short_format(), cited_rules=sorted(set(cited)), scoped_files=scoped_unique,
        capsule_hash=chash, prompt_payload=prompt,
    )
