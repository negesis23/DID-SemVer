from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.telemetry.swarm_log import log_swarm_event
from didsemver.application.swarm.orchestrator.run_isolated_subagent import run_isolated_subagent
from didsemver.application.swarm.orchestrator.run_worktree_isolated_subagent import (
    run_worktree_isolated_subagent,
)
from didsemver.application.swarm.orchestrator.tty_guard import _tty_guard


def run_consensus_swarm(
    project_root: Path,
    use_worktree: bool = False,
    runner_cmd: str | None = None,
    max_workers: int | None = None,
) -> dict[str, Any]:
    t0, snap = time.monotonic(), scan_governance(project_root)
    cfg = load_config(project_root)
    workers = max_workers if max_workers is not None else cfg.swarm.max_workers
    roles, fn = [
        "feature-implementer", "security-auditor", "verifier",
    ], run_worktree_isolated_subagent if use_worktree else run_isolated_subagent
    all_receipts: list[Any] = []
    passed: list[str] = []
    blocked: list[str] = []
    log_swarm_event(
        project_root,
        "START",
        "SWARM-ROOT",
        ",".join(snap.features) or "NONE",
        "orchestrator",
        f"Launching 3-role consensus (worktree={use_worktree}, features={len(snap.features)})",
    )
    with _tty_guard():
        for feat in snap.features:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                res = [f.result() for f in as_completed([pool.submit(
                    fn,
                    project_root,
                    feat,
                    role,
                    runner_cmd,
                ) for role in roles])]
            all_receipts.extend(r.model_dump() for r in res)
            ok = all(r.status == "COMPLETED" for r in res)
            (passed if ok else blocked).append(feat)
            log_swarm_event(
                project_root, "CONSENSUS", "SWARM-VOTE", feat, "3-role",
                f"{'PASSED (3/3)' if ok else 'BLOCKED'}",
            )
    dur_ms = int((time.monotonic() - t0) * 1000)
    return {
        "semver": snap.version.format(),
        "short_version": snap.version.short_format(),
        "topology": "consensus-3role" + ("+worktree" if use_worktree else ""),
        "passed_features": passed,
        "blocked_features": blocked,
        "receipts_count": len(all_receipts),
        "duration_ms": dur_ms,
        "log_file": ".agent-gov/SWARM_LOG.jsonl",
        "receipts": all_receipts,
    }
