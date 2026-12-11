from __future__ import annotations

from enum import StrEnum

from didsemver.domain.models.stage_code_mixin import StageCodeMixin
from didsemver.domain.models.stage_from_code_mixin import StageFromCodeMixin
from didsemver.domain.models.stage_label_mixin import StageLabelMixin
from didsemver.domain.models.stage_order_mixin import StageOrderMixin


class Stage(StageOrderMixin, StageLabelMixin, StageCodeMixin, StageFromCodeMixin, StrEnum):
    DRF = "0x00-DRF"
    PRT = "0x01-PRT"
    ALP = "0x02-ALP"
    BET = "0x03-BET"
    RCD = "0x04-RCD"
    PRD = "0x05-PRD"
