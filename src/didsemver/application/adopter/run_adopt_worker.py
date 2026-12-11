from __future__ import annotations

import hashlib
import json
import shlex
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.security.signing import sign_text
from didsemver.adapters.telemetry.ledger import capture_memory
from didsemver.adapters.telemetry.swarm_log import log_swarm_event
from didsemver.application.adopter.adopt_receipts_dir import _adopt_receipts_dir
from didsemver.application.swarm.orchestrator import (
    _WORKTREE_LOCK,
    SubagentReceipt,
    _non_tty_env,
    _strip_ansi,
    _tty_guard,
)
from didsemver.application.swarm.watchdog import is_circuit_open, record_outcome
from didsemver.domain.models import Category
from didsemver.domain.topology import feature_slug, resolve_feature_dir


def _run_adopt_worker(
    project_root: Path,
    domain_info: dict[str, Any],
    role: str,
    runner_cmd: str | None = None,
    use_worktree: bool = False,
    log_root: Path | None = None,
    timeout_s: int | None = None,
) -> SubagentReceipt:
    t0, started = time.monotonic(), datetime.now(UTC).isoformat()
    lroot = log_root or project_root
    cfg = load_config(lroot)
    eff_timeout = timeout_s if timeout_s is not None else cfg.swarm.timeout_s
    prompt_max = cfg.swarm.capsule_max_prompt_chars
    sum_max = cfg.swarm.summary_max_chars
    log_max = cfg.swarm.log_preview_chars
    allowed_runners = set(cfg.swarm.allowed_runners)

    feat = domain_info["feature"]
    snap = scan_governance(project_root)

    chunks: list[str] = []
    for rel in [*domain_info["impl_files"][:6], *domain_info["test_files"][:4]]:
        fp = project_root / rel
        if fp.is_file():
            chunks.append(f"=== {rel} ===\n{fp.read_text(encoding='utf-8', errors='ignore')[:prompt_max]}")
    _, fdir = resolve_feature_dir(project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name, feat)
    spec_p = fdir / "SPECS.md"
    if spec_p.is_file():
        chunks.append(f"=== SPECS.md ===\n{spec_p.read_text(encoding='utf-8')}")

    payload = f"[ADOPT SUBAGENT | ROLE: {role} | FEATURE: {feat}]\n\n" + "\n\n".join(chunks)
    chash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
    sid = f"ADOPT-{feature_slug(feat)}-{role.split('-')[0][:3].upper()}-{chash[:6]}"

    open_flag, open_reason = is_circuit_open(lroot, feat, role)
    if open_flag:
        log_swarm_event(lroot, "CIRCUIT", sid, feat, role, open_reason)
        return SubagentReceipt(
            subagent_id=sid,
            feature=feat,
            role=role,
            status="CIRCUIT_OPEN",
            semver=snap.version.format(),
            short_version=snap.version.short_format(),
            capsule_hash=chash,
            started_at=started,
            finished_at=datetime.now(UTC).isoformat(),
            output_summary=open_reason,
        )

    log_swarm_event(
        lroot, "ADOPT_CAPSULE", sid, feat, role,
        f"Built adopt capsule hash={chash} files={len(domain_info['impl_files'])}",
    )
    status = "COMPLETED"
    summary = (
        f"Mapped {len(domain_info['impl_files'])} impl, {len(domain_info['test_files'])} test, "
        f"{len(domain_info['symbols'])} symbols."
    )

    if runner_cmd:
        cmd = shlex.split(runner_cmd)
        if not cmd or Path(cmd[0]).name not in allowed_runners:
            bin_name = cmd[0] if cmd else ""
            raise ValueError(
                f"Security Veto: runner_cmd binary `{bin_name}` "
                f"not in allowed_runners {sorted(allowed_runners)}"
            )
        work_root = project_root
        wt_rel = f".agent-gov/.worktrees/{sid}"
        wt_ok = False
        if use_worktree:
            from didsemver.adapters.git.ops import git_worktree
            with _WORKTREE_LOCK:
                wt_res = git_worktree(project_root, action="add", path=wt_rel, branch=f"adopt/{sid}")
            wt_ok = bool(wt_res.get("ok"))
            if wt_ok:
                work_root = Path(wt_res["path"])
        try:
            with _tty_guard():
                proc = subprocess.run(
                    cmd,
                    input=payload,
                    text=True,
                    capture_output=True,
                    cwd=str(work_root),
                    env=_non_tty_env(),
                    start_new_session=True,
                    timeout=eff_timeout,
                )
            clean_out = _strip_ansi(proc.stdout or "")
            clean_err = _strip_ansi(proc.stderr or "")
            status = "FAILED" if proc.returncode != 0 else "COMPLETED"
            raw_sum = (
                (clean_err or clean_out or f"Exit {proc.returncode}")
                if proc.returncode != 0
                else (clean_out or summary)
            )
            summary = raw_sum[:sum_max]
        except subprocess.TimeoutExpired:
            status, summary = "TIMEOUT", f"Adopt runner `{cmd[0]}` exceeded {eff_timeout}s timeout"
        finally:
            if use_worktree and wt_ok:
                from didsemver.adapters.git.ops import git_worktree
                with _WORKTREE_LOCK:
                    git_worktree(project_root, action="remove", path=str(work_root), branch=f"adopt/{sid}")

    record_outcome(lroot, feat, role, status, summary)
    rec = SubagentReceipt(
        subagent_id=sid,
        feature=feat,
        role=role,
        status=status,
        semver=snap.version.format(),
        short_version=snap.version.short_format(),
        capsule_hash=chash,
        started_at=started,
        finished_at=datetime.now(UTC).isoformat(),
        output_summary=summary,
    )
    unsigned = rec.model_dump(exclude={"key_id", "signature"})
    kid, sig = sign_text(lroot, json.dumps(unsigned, sort_keys=True))
    rec.key_id, rec.signature = kid, sig
    (_adopt_receipts_dir(lroot) / f"{sid}.json").write_text(
        rec.model_dump_json(indent=2) + "\n",
        encoding="utf-8",
    )
    capture_memory(
        lroot, snap.version.format(), runner_cmd or "didsemver-adopter", feat, f"Adopt {sid} {status}",
        rec.model_dump(), sid,
    )
    log_swarm_event(
        lroot, "ADOPT_RECEIPT", sid, feat, role, f"{status}: {summary[:log_max]}",
        duration_ms=int((time.monotonic() - t0) * 1000),
    )
    return rec
