from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.scanner.load_manifest_state import _load_manifest_state
from didsemver.adapters.analysis.scanner.merge_rules import _merge_rules
from didsemver.adapters.config import load_config
from didsemver.adapters.security.hasher import compute_merkle_root, compute_source_merkle
from didsemver.domain.gates import GateContext, run_gates
from didsemver.domain.models import Category, DidSemVer, GovernanceSnapshot, RuleNode, Stage, Violation
from didsemver.domain.parser import parse_governance_markdown
from didsemver.domain.topology import discover_feature_dirs


def scan_governance(project_root: Path, target_stage: Stage | None = None) -> GovernanceSnapshot:
    gov_dir = project_root / ".agent-gov"
    cfg = load_config(project_root)
    manifest_state, prev_manifest = _load_manifest_state(project_root)

    rules: dict[str, RuleNode] = {}
    spec_viols: list[Violation] = []
    features: list[str] = []

    if gov_dir.is_dir():
        for cat in (Category.K1_KERNEL, Category.K2_INVARIANT):
            cdir = gov_dir / cat.dir_name
            if cdir.is_dir():
                for md_p in sorted(cdir.rglob("*.md")):
                    r, v = parse_governance_markdown(md_p, cat)
                    _merge_rules(rules, r, spec_viols)
                    spec_viols.extend(v)
        k3_dir = gov_dir / Category.K3_DOMAIN.dir_name
        for feat_key, (_fdir, md_files) in discover_feature_dirs(k3_dir).items():
            features.append(feat_key)
            for md_p in md_files:
                r, v = parse_governance_markdown(md_p, Category.K3_DOMAIN, feature=feat_key)
                _merge_rules(rules, r, spec_viols)
                spec_viols.extend(v)

    src_merkle = compute_source_merkle(project_root, cfg)
    merkle_root = compute_merkle_root({k: v.content_hash for k, v in rules.items()}, src_merkle)

    if prev_manifest:
        try:
            ver = DidSemVer.parse(prev_manifest.version)
        except ValueError:
            ver = DidSemVer(stage=Stage.DRF, ast_proof=merkle_root[:8])
    else:
        ver = DidSemVer(stage=Stage.DRF, ast_proof=merkle_root[:8])

    eff_stage = target_stage or ver.stage
    ctx = GateContext(
        root=project_root, cfg=cfg, rules=rules, features=features,
        target_stage=eff_stage, source_merkle=src_merkle, merkle_root=merkle_root,
        manifest_state=manifest_state, spec_violations=spec_viols,
    )
    violations = run_gates(ctx)
    passed = not any(v.severity.value == "BLOCKER" for v in violations)
    reason = (
        "All active gates satisfied"
        if passed
        else f"{len(violations)} gate violation(s) at {eff_stage.value}"
    )

    return GovernanceSnapshot(
        root_dir=str(project_root), version=ver, profile=cfg.profile, rules=rules,
        violations=violations, features=features, merkle_root=merkle_root, source_merkle=src_merkle,
        evidence=ctx.evidence,
        manifest_state=manifest_state,
        gatekeeper_passed=passed,
        gatekeeper_reason=reason,
    )
