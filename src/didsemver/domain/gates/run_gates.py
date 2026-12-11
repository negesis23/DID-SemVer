from __future__ import annotations

from typing import List

from didsemver.domain.gates.check_alp import _check_alp
from didsemver.domain.gates.check_bet import _check_bet
from didsemver.domain.gates.check_drf import _check_drf
from didsemver.domain.gates.check_prd import _check_prd
from didsemver.domain.gates.check_prt import _check_prt
from didsemver.domain.gates.check_rcd import _check_rcd
from didsemver.domain.gates.gate_context import GateContext
from didsemver.domain.models import Stage, Violation


def run_gates(ctx: GateContext) -> List[Violation]:
    checks = [
        (Stage.DRF, _check_drf),
        (Stage.PRT, _check_prt),
        (Stage.ALP, _check_alp),
        (Stage.BET, _check_bet),
        (Stage.RCD, _check_rcd),
        (Stage.PRD, _check_prd),
    ]
    all_v: List[Violation] = []
    for st, fn in checks:
        if ctx.target_stage.order >= st.order:
            all_v.extend(fn(ctx))
    return all_v
