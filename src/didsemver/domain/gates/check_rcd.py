from __future__ import annotations

import json

from didsemver.adapters.security.signing import verify_text
from didsemver.domain.gates.gate_context import GateContext
from didsemver.domain.gates.inactive_features import _inactive_features
from didsemver.domain.gates.v import _v
from didsemver.domain.models import Stage, Violation
from didsemver.domain.topology import feature_slug


def _check_rcd(ctx: GateContext) -> list[Violation]:
    out: list[Violation] = []
    inactive = _inactive_features(ctx.root)
    for rule in ctx.rules.values():
        if rule.feature in inactive:
            continue
        if rule.checkboxes_total > 0 and rule.checkboxes_done < rule.checkboxes_total:
            out.append(_v(
                "CHECKBOX_INCOMPLETE",
                Stage.RCD,
                f"{rule.rule_id}: {rule.checkboxes_done}/{rule.checkboxes_total} checkboxes completed",
                rule,
            ))
    rdir = ctx.root / ".agent-gov" / "SUBAGENT_RECEIPTS"
    for feat in ctx.features:
        if feat in inactive:
            continue
        signed_roles: set[str] = set()
        if rdir.is_dir():
            for rp in rdir.glob(f"SUB-{feature_slug(feat)}-*.json"):
                try:
                    rec = json.loads(rp.read_text(encoding="utf-8"))
                    sig, kid = rec.pop("signature", ""), rec.pop("key_id", "")
                    if (
                        rec.get("feature") == feat
                        and rec.get("status") == "COMPLETED"
                        and sig
                        and kid
                        and verify_text(ctx.root, json.dumps(rec, sort_keys=True), kid, sig)
                    ):
                        signed_roles.add(rec.get("role", ""))
                except Exception:
                    continue
        if len(signed_roles) < 3:
            out.append(_v(
                "CONSENSUS_MISSING",
                Stage.RCD,
                f"{feat} requires 3/3 signed COMPLETED subagent receipts (got {len(signed_roles)})",
            ))
    return out
