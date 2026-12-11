from __future__ import annotations

from didsemver.domain.gates.gate_context import GateContext
from didsemver.domain.gates.v import _v
from didsemver.domain.models import Stage, Violation


def _check_prd(ctx: GateContext) -> list[Violation]:
    out: list[Violation] = []
    if ctx.manifest_state != "valid":
        out.append(_v(
            "MANIFEST_REQUIRED",
            Stage.PRD,
            "0x05-PRD requires a valid Ed25519-signed MANIFEST.lock",
            file=str(ctx.root / ".agent-gov" / "MANIFEST.lock"),
        ))
    lp = ctx.root / ".agent-gov" / "LEDGER.jsonl"
    if not lp.is_file() or not lp.read_text(encoding="utf-8").strip():
        out.append(_v(
            "LEDGER_EMPTY",
            Stage.PRD,
            "0x05-PRD requires a non-empty signed LEDGER.jsonl",
            file=str(lp),
        ))
    return out
