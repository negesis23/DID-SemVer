from __future__ import annotations

import hashlib
import shlex
import subprocess
import time
from pathlib import Path

from didsemver.domain.gates.gate_context import GateContext
from didsemver.domain.gates.gates_constants import _SHELL_META_RE
from didsemver.domain.gates.inactive_features import _inactive_features
from didsemver.domain.gates.v import _v
from didsemver.domain.models import Category, ExecEvidence, Stage, Violation


def _check_bet(ctx: GateContext) -> list[Violation]:
    out: list[Violation] = []
    inactive = _inactive_features(ctx.root)
    allowed_names = {Path(c).name for c in ctx.cfg.allow_verify_cmds}
    disallowed_flags = set(ctx.cfg.security.disallowed_inline_flags)
    default_timeout = ctx.cfg.analysis.verify_default_timeout_s
    out_max = ctx.cfg.analysis.verify_output_max_chars

    for rule in ctx.rules.values():
        if rule.category != Category.K3_DOMAIN or rule.feature in inactive:
            continue
        cmd_str = rule.spec.verify.cmd.strip()
        if not cmd_str:
            if rule.rule_id.endswith("-01.1"):
                out.append(_v(
                    "VERIFY_CMD_MISSING",
                    Stage.BET,
                    f"Stage {ctx.target_stage.value} requires `verify.cmd` in {rule.rule_id}",
                    rule,
                ))
            continue
        if _SHELL_META_RE.search(cmd_str):
            out.append(_v(
                "VERIFY_CMD_DISALLOWED",
                Stage.BET,
                f"Shell metacharacters disallowed in verify.cmd `{cmd_str}`",
                rule,
            ))
            continue
        try:
            parts = shlex.split(cmd_str)
        except ValueError as exc:
            out.append(_v(
                "VERIFY_CMD_DISALLOWED",
                Stage.BET,
                f"Malformed verify.cmd `{cmd_str}`: {exc}",
                rule,
            ))
            continue
        bin_name = Path(parts[0]).name if parts else ""
        if not parts or bin_name not in allowed_names:
            out.append(_v(
                "VERIFY_CMD_DISALLOWED",
                Stage.BET,
                f"Command `{parts[0] if parts else ''}` not in allow_verify_cmds",
                rule,
            ))
            continue
        if bin_name in (
            "python", "python3", "node", "npx",
        ) and any(tok in disallowed_flags for tok in parts[1:]):
            out.append(_v(
                "VERIFY_CMD_DISALLOWED",
                Stage.BET,
                f"Inline execution flags ({sorted(disallowed_flags)}) disallowed in verify.cmd",
                rule,
            ))
            continue

        eff_timeout = (
            rule.spec.verify.timeout_s if rule.spec.verify.timeout_s is not None else default_timeout
        )
        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                parts, cwd=str(ctx.root), text=True, capture_output=True, timeout=eff_timeout,
            )
        except (subprocess.TimeoutExpired, OSError) as exc:
            out.append(_v("VERIFY_FAILED", Stage.BET, f"`{cmd_str}` execution error: {exc}", rule))
            continue
        dur_ms = int((time.monotonic() - t0) * 1000)
        digest = hashlib.sha256((proc.stdout + proc.stderr).encode("utf-8")).hexdigest()
        ctx.evidence.append(ExecEvidence(
            cmd=cmd_str,
            exit_code=proc.returncode,
            duration_ms=dur_ms,
            output_sha256=digest,
        ))
        if proc.returncode != 0:
            out.append(_v(
                "VERIFY_FAILED",
                Stage.BET,
                f"`{cmd_str}` exited {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:out_max]}",
                rule,
            ))
    return out
