from __future__ import annotations

import shlex
from pathlib import Path

from didsemver.adapters.config import load_config
from didsemver.adapters.telemetry.swarm_log import log_swarm_event
from didsemver.application.swarm.orchestrator.build_isolated_capsule import build_isolated_capsule
from didsemver.application.swarm.orchestrator.orchestrator_constants import _WORKTREE_LOCK
from didsemver.application.swarm.orchestrator.run_isolated_subagent import run_isolated_subagent
from didsemver.application.swarm.orchestrator.save_signed_receipt import _save_signed_receipt
from didsemver.application.swarm.orchestrator.subagent_receipt import SubagentReceipt


def run_worktree_isolated_subagent(
    project_root: Path,
    feature: str,
    role: str = "feature-implementer",
    runner_cmd: str | None = None,
) -> SubagentReceipt:
    from didsemver.adapters.git.ops import git_worktree

    cfg = load_config(project_root)
    allowed_runners = set(cfg.swarm.allowed_runners)

    if runner_cmd:
        cmd = shlex.split(runner_cmd)
        if not cmd or Path(cmd[0]).name not in allowed_runners:
            bin_name = cmd[0] if cmd else ""
            raise ValueError(
                f"Security Veto: runner_cmd binary `{bin_name}` "
                f"not in allowed_runners {sorted(allowed_runners)}"
            )

    capsule = build_isolated_capsule(project_root, feature, role=role)
    wt_rel = f".agent-gov/.worktrees/{capsule.subagent_id}"
    with _WORKTREE_LOCK:
        wt_res = git_worktree(project_root, action="add", path=wt_rel, branch=f"sub/{capsule.subagent_id}")
    wt_root = Path(wt_res.get("path", project_root)) if wt_res.get("ok") else project_root
    log_swarm_event(
        project_root, "WORKTREE", capsule.subagent_id, capsule.feature, role,
        f"Mounted worktree={wt_rel} ok={wt_res.get('ok')}",
    )
    try:
        rec = run_isolated_subagent(wt_root, feature, role=role, runner_cmd=runner_cmd, log_root=project_root)
        rec.output_summary = f"[worktree:{wt_rel}] {rec.output_summary}"
        return _save_signed_receipt(project_root, rec)
    finally:
        if wt_res.get("ok"):
            with _WORKTREE_LOCK:
                git_worktree(
                    project_root, action="remove", path=str(wt_root), branch=f"sub/{capsule.subagent_id}",
                )
