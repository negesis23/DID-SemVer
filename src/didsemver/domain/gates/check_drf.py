from __future__ import annotations

import re

from didsemver.adapters.config import load_profiles
from didsemver.adapters.telemetry.ledger import verify_chain
from didsemver.domain.gates.detect_dep_cycles import _detect_dep_cycles
from didsemver.domain.gates.gate_context import GateContext
from didsemver.domain.gates.inactive_features import _inactive_features
from didsemver.domain.gates.v import _v
from didsemver.domain.models import Category, Severity, Stage, Violation
from didsemver.domain.topology import resolve_feature_dir


def _check_drf(ctx: GateContext) -> list[Violation]:
    out = list(ctx.spec_violations)
    prof = load_profiles().get(ctx.cfg.profile) or load_profiles()["generic"]
    inactive = _inactive_features(ctx.root)
    ears_re = re.compile(r"^\s*(?:[-*]\s+)?WHEN\b.+\bTHE SYSTEM SHALL\b.+", re.IGNORECASE)
    for rule in ctx.rules.values():
        if rule.feature in inactive:
            continue
        for req in rule.spec.ears:
            if not ears_re.match(req):
                out.append(_v(
                    "EARS_SYNTAX_INVALID",
                    Stage.DRF,
                    (
                        f"{rule.rule_id}: EARS requirement `{req[:60]}` "
                        "must start with `WHEN ... THE SYSTEM SHALL ...`"
                    ),
                    rule,
                ))
        for rsk in rule.spec.normalized_risks():
            if rsk.level not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
                out.append(_v(
                    "RISK_INVALID_LEVEL",
                    Stage.DRF,
                    (
                        f"{rule.rule_id}: invalid potential_risk level `{rsk.level}` "
                        "(use LOW|MEDIUM|HIGH|CRITICAL)"
                    ),
                    rule,
                ))
        for dep in rule.spec.depends:
            if dep not in ctx.rules:
                out.append(_v(
                    "REF_DANGLING",
                    Stage.DRF,
                    f"{rule.rule_id} depends on unknown rule `{dep}`",
                    rule,
                ))
            elif ctx.rules[dep].feature in inactive:
                out.append(_v(
                    "REF_DEPRECATED",
                    Stage.DRF,
                    f"{rule.rule_id} depends on inactive/deprecated rule `{dep}`",
                    rule,
                    severity=Severity.WARNING,
                ))
    out.extend(_detect_dep_cycles(ctx.rules, inactive))

    for feat in ctx.features:
        if feat in inactive:
            continue
        _, fdir = resolve_feature_dir(ctx.root / ".agent-gov" / Category.K3_DOMAIN.value, feat)
        for req in prof.required_files:
            if not (fdir / req).is_file():
                out.append(_v(
                    "FEATURE_FILE_MISSING",
                    Stage.DRF,
                    f"{feat} missing required `{req}` (profile={ctx.cfg.profile})",
                    file=str(fdir),
                ))
    if ctx.manifest_state == "tampered":
        out.append(_v(
            "MANIFEST_TAMPERED",
            Stage.DRF,
            "MANIFEST.lock Ed25519 signature invalid (tampered outside didsemver)",
            file=str(ctx.root / ".agent-gov" / "MANIFEST.lock"),
        ))
    for prob in verify_chain(ctx.root):
        out.append(_v(
            "LEDGER_BROKEN",
            Stage.DRF,
            f"LEDGER.jsonl integrity failure: {prob}",
            file=str(ctx.root / ".agent-gov" / "LEDGER.jsonl"),
        ))
    return out
