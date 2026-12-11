from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.application.swarm.orchestrator.run_isolated_subagent import run_isolated_subagent
from didsemver.application.swarm.orchestrator.subagent_receipt import SubagentReceipt


def dispatch_all_features(
    project_root: Path,
    role: str = "feature-implementer",
    runner_cmd: str | None = None,
) -> list[SubagentReceipt]:
    feats = scan_governance(project_root).features
    if not feats:
        return []
    with ThreadPoolExecutor(max_workers=min(4, len(feats))) as pool:
        return sorted(
            [f.result() for f in as_completed([pool.submit(
                run_isolated_subagent,
                project_root,
                ft,
                role,
                runner_cmd,
            ) for ft in feats])],
            key=lambda r: r.feature,
        )
