from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from didsemver.adapters.analysis.scanner import _git_head_short, scan_governance
from didsemver.adapters.security.signing import sign_text
from didsemver.adapters.telemetry.ledger import append_ledger_entry, record_telemetry
from didsemver.application.doc_generator.write_agent_card import write_agent_card
from didsemver.domain.compiler.commits_since_last_tag import _commits_since_last_tag
from didsemver.domain.compiler.write_violations_report import _write_violations_report
from didsemver.domain.conventional import compute_semver_bump_from_commits
from didsemver.domain.models import Category, GovernanceSnapshot, Stage
from didsemver.domain.narrator import narrate_version
from didsemver.resources.template_renderer import render_template


def compile_and_bump(
    project_root: Path,
    promote_stage: Stage | None = None,
    demote_stage: Stage | None = None,
    demote_reason: str = "",
    bump_override: str | None = None,
    dry_run: bool = False,
) -> GovernanceSnapshot:
    target = demote_stage or promote_stage
    snap = scan_governance(project_root, target_stage=target)
    gov_dir = project_root / ".agent-gov"
    ver = snap.version

    if demote_stage and demote_stage.order < ver.stage.order:
        ver.stage = demote_stage
        if not dry_run:
            record_telemetry(
                project_root, "STAGE_DEMOTED", "compiler",
                {"to": demote_stage.value, "reason": demote_reason or "manual demote"},
            )
    elif not snap.gatekeeper_passed:
        if not dry_run:
            gov_dir.mkdir(parents=True, exist_ok=True)
            _write_violations_report(gov_dir, snap)
        return snap
    elif promote_stage and promote_stage.order > ver.stage.order:
        ver.stage = promote_stage

    bump = (bump_override or "").upper()
    if bump not in ("MAJOR", "MINOR", "PATCH"):
        cc_bump = compute_semver_bump_from_commits(_commits_since_last_tag(project_root))
        bump = cc_bump if cc_bump in ("MAJOR", "MINOR", "PATCH") else "PATCH"

    if bump == "MAJOR":
        ver.k3_major += 1
        ver.k3_minor = 0
        ver.k3_patch = 0
        ver.breaking = True
        ver.semantic_label = "breaking"
    elif bump == "MINOR":
        ver.k3_minor += 1
        ver.k3_patch = 0
        ver.breaking = False
        ver.semantic_label = "feat"
    else:
        ver.k3_patch += 1
        ver.breaking = False

    ver.ast_proof = snap.merkle_root[:8]
    ver.k1_citations = [r.rule_id for r in snap.rules.values() if r.category == Category.K1_KERNEL][:3]
    ver.k2_citations = [r.rule_id for r in snap.rules.values() if r.category == Category.K2_INVARIANT][:3]
    ver.k3_citations = [r.rule_id for r in snap.rules.values() if r.category == Category.K3_DOMAIN][:4]
    ver.tsk_citations = sorted({r.spec.branch for r in snap.rules.values() if r.spec.branch})[:3]
    ver.iss_citations = sorted({r.spec.issue for r in snap.rules.values() if r.spec.issue})[:3]
    head = _git_head_short(project_root)
    ver.git_citations = [head] if head != "UNCOMMITTED" else []

    if dry_run:
        return snap

    gov_dir.mkdir(parents=True, exist_ok=True)
    vp = gov_dir / "VIOLATIONS.md"
    if vp.exists():
        vp.unlink()

    ts = datetime.now(UTC).isoformat()
    human_summary = narrate_version(ver, snap=snap, project_root=project_root, mode="concise")
    unsigned = {
        "short_version": ver.short_format(),
        "gov_digest": ver.gov_digest(),
        "version": ver.format(),
        "human_summary": human_summary,
        "profile": snap.profile,
        "stage": ver.stage.value,
        "merkle_root": snap.merkle_root,
        "source_merkle": snap.source_merkle,
        "updated_at": ts,
        "rules_count": len(snap.rules),
        "features": snap.features,
        "rule_hashes": {k: v.content_hash for k, v in sorted(snap.rules.items())},
        "evidence": [e.model_dump() for e in snap.evidence],
    }
    kid, sig = sign_text(project_root, json.dumps(unsigned, sort_keys=True))
    signed_manifest = {**unsigned, "key_id": kid, "signature": sig}
    (gov_dir / "MANIFEST.lock").write_text(json.dumps(signed_manifest, indent=2) + "\n", encoding="utf-8")

    append_ledger_entry(project_root, ver.short_format(), ver.format(), snap.merkle_root, ver.stage.value)
    lp = gov_dir / "VERSION_LEDGER.md"
    entry = render_template(
        "compiler/VERSION_LEDGER_ENTRY.md.j2",
        short_version=ver.short_format(),
        gov_digest=ver.gov_digest(),
        vector=ver.format(),
        human_summary=human_summary,
        bump=bump,
        timestamp=ts,
        profile=snap.profile,
        merkle_root=snap.merkle_root,
        key_id=kid,
    )
    header = (
        lp.read_text(encoding="utf-8")
        if lp.exists()
        else render_template("compiler/VERSION_LEDGER_HEADER.md.j2")
    )
    lp.write_text(header + entry, encoding="utf-8")
    write_agent_card(project_root, snap)
    return snap
