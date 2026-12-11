from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field

from didsemver.domain.models.did_sem_ver_explain_mixin import DidSemVerExplainMixin
from didsemver.domain.models.did_sem_ver_format_mixin import DidSemVerFormatMixin
from didsemver.domain.models.did_sem_ver_gov_digest_mixin import DidSemVerGovDigestMixin
from didsemver.domain.models.did_sem_ver_parse_mixin import DidSemVerParseMixin
from didsemver.domain.models.did_sem_ver_short_format_mixin import DidSemVerShortFormatMixin
from didsemver.domain.models.stage import Stage


class DidSemVer(
    DidSemVerExplainMixin,
    DidSemVerFormatMixin,
    DidSemVerGovDigestMixin,
    DidSemVerShortFormatMixin,
    DidSemVerParseMixin,
    BaseModel,
):
    model_config = ConfigDict(extra="ignore")
    stage: Stage = Stage.ALP
    epoch: int = 1
    k1_kernel: int = 1
    k2_invariant: int = 1
    k3_major: int = 1
    k3_minor: int = 0
    k3_patch: int = 0
    semantic_label: str = "feat"
    breaking: bool = False
    k1_citations: List[str] = Field(default_factory=list)
    k2_citations: List[str] = Field(default_factory=list)
    k3_citations: List[str] = Field(default_factory=list)
    tsk_citations: List[str] = Field(default_factory=list)
    iss_citations: List[str] = Field(default_factory=list)
    git_citations: List[str] = Field(default_factory=list)
    ast_proof: str = "00000000"
