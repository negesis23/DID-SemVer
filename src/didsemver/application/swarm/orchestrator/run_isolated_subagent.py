from __future__ import annotations

import shlex
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.telemetry.ledger import capture_memory, record_telemetry
from didsemver.adapters.telemetry.swarm_log import log_swarm_event
from didsemver.application.swarm.orchestrator.build_isolated_capsule import build_isolated_capsule
from didsemver.application.swarm.orchestrator.non_tty_env import _non_tty_env
from didsemver.application.swarm.orchestrator.orchestrator_constants import _VERDICT_BLOCKED_RE
from didsemver.application.swarm.orchestrator.save_signed_receipt import _save_signed_receipt
from didsemver.application.swarm.orchestrator.strip_ansi import _strip_ansi
from didsemver.application.swarm.orchestrator.subagent_receipt import SubagentReceipt
from didsemver.application.swarm.orchestrator.tty_guard import _tty_guard
from didsemver.application.swarm.watchdog import is_circuit_open, record_outcome


def run_isolated_subagent(
    project_root: Path,
    feature: str,
    role: str = "feature-implementer",
    runner_cmd: str | None = None,
    log_root: Path | None = None,
    timeout_s: int | None = None,
) -> SubagentReceipt:
    t0, started, lroot = time.monotonic(), datetime.now(UTC).isoformat(), log_root or project_root
    cfg = load_config(lroot)
    eff_timeout = timeout_s if timeout_s is not None else cfg.swarm.timeout_s
    sum_max = cfg.swarm.summary_max_chars
    log_max = cfg.swarm.log_preview_chars
    allowed_runners = set(cfg.swarm.allowed_runners)

    capsule = build_isolated_capsule(project_root, feature, role=role)

    open_flag, open_reason = is_circuit_open(lroot, capsule.feature, role)
    if open_flag:
        log_swarm_event(lroot, "CIRCUIT", capsule.subagent_id, capsule.feature, role, open_reason)
        return _save_signed_receipt(
            lroot,
            SubagentReceipt(
                subagent_id=capsule.subagent_id,
                feature=capsule.feature,
                role=role,
                status="CIRCUIT_OPEN",
                semver=capsule.semver,
                short_version=capsule.short_version,
                capsule_hash=capsule.capsule_hash,
                started_at=started,
                finished_at=datetime.now(UTC).isoformat(),
                output_summary=open_reason,
            ),
        )

    log_swarm_event(
        lroot,
        "CAPSULE",
        capsule.subagent_id,
        capsule.feature,
        role,
        f"Built capsule hash={capsule.capsule_hash} rules={len(capsule.cited_rules)}",
    )
    record_telemetry(
        lroot,
        "SUBAGENT_SPAWN",
        runner_cmd or "didsemver-isolated-worker",
        {"subagent_id": capsule.subagent_id},
        semver=capsule.semver,
    )

    status = "COMPLETED"
    summary = (
        f"Verified {len(capsule.cited_rules)} rules "
        f"across {len(capsule.scoped_files)} scoped .md files."
    )
    if runner_cmd:
        cmd = shlex.split(runner_cmd)
        if not cmd or Path(cmd[0]).name not in allowed_runners:
            bin_name = cmd[0] if cmd else ""
            raise ValueError(
                f"Security Veto: runner_cmd binary `{bin_name}` "
                f"not in allowed_runners {sorted(allowed_runners)}"
            )
        try:
            with _tty_guard():
                proc = subprocess.run(
                    cmd,
                    input=capsule.prompt_payload,
                    text=True,
                    capture_output=True,
                    cwd=str(project_root),
                    env=_non_tty_env(),
                    start_new_session=True,
                    timeout=eff_timeout,
                )
            clean_out = _strip_ansi(proc.stdout or "")
            clean_err = _strip_ansi(proc.stderr or "")
            if proc.returncode != 0:
                status = "FAILED"
                summary = (clean_err or clean_out or f"Exit {proc.returncode}")[:sum_max]
            elif _VERDICT_BLOCKED_RE.search(clean_out):
                status = "BLOCKED"
                summary = (clean_out or summary)[:sum_max]
            else:
                status = "COMPLETED"
                summary = (clean_out or summary)[:sum_max]
        except subprocess.TimeoutExpired:
            status, summary = "TIMEOUT", f"Runner `{cmd[0]}` exceeded {eff_timeout}s watchdog timeout"
    else:
        snap = scan_governance(project_root)
        feat_marker = f"/03_DOMAIN_TOPOLOGY/{capsule.feature}/"
        f_viols = [
            v for v in snap.violations
            if not v.source_file or feat_marker in v.source_file.replace("\\", "/")
        ]
        if f_viols:
            status, summary = "BLOCKED", "; ".join(f"{v.code}: {v.message}" for v in f_viols)

    tripped, rep_cnt = record_outcome(lroot, capsule.feature, role, status, summary)
    if tripped:
        log_swarm_event(
            lroot,
            "CIRCUIT",
            capsule.subagent_id,
            capsule.feature,
            role,
            f"Tripped Circuit Breaker after {rep_cnt} identical failures",
        )

    dur_ms = int((time.monotonic() - t0) * 1000)
    rec = _save_signed_receipt(
        lroot,
        SubagentReceipt(
            subagent_id=capsule.subagent_id,
            feature=capsule.feature,
            role=role,
            status=status,
            semver=capsule.semver,
            short_version=capsule.short_version,
            capsule_hash=capsule.capsule_hash,
            started_at=started,
            finished_at=datetime.now(UTC).isoformat(),
            output_summary=summary,
        ),
    )
    capture_memory(
        lroot,
        capsule.semver,
        runner_cmd or "didsemver-isolated-worker",
        capsule.feature,
        f"Subagent {capsule.subagent_id} {status}",
        rec.model_dump(),
        capsule.subagent_id,
    )
    log_swarm_event(
        lroot,
        "RECEIPT",
        capsule.subagent_id,
        capsule.feature,
        role,
        f"{status}: {summary[:log_max]}",
        duration_ms=dur_ms,
    )
    return rec
