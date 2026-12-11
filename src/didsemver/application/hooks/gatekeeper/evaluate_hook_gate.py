from __future__ import annotations

import fnmatch
import os
import re
from pathlib import Path
from typing import Any

from jsonschema import ValidationError, validate

from didsemver.adapters.analysis.ast_analyzer import scan_secrets
from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.telemetry.ledger import capture_memory, record_telemetry
from didsemver.application.hooks.gatekeeper.extract_fields import _extract_fields
from didsemver.application.hooks.gatekeeper.gatekeeper_constants import HOOK_PAYLOAD_SCHEMA
from didsemver.application.learner import write_lean_index
from didsemver.application.swarm.leases import acquire_lease
from didsemver.domain.compiler.validate_governance import validate_governance
from didsemver.domain.conventional import validate_commit_message
from didsemver.domain.models import Category


def evaluate_hook_gate(project_root: Path, hook_name: str, payload: dict[str, Any]) -> tuple[bool, str]:
    try:
        validate(instance=payload, schema=HOOK_PAYLOAD_SCHEMA)
    except ValidationError as exc:
        return False, f"Malformed hook payload: {exc.message}"

    cfg = load_config(project_root)
    protected_paths = cfg.protected_gov_paths
    log_preview = cfg.swarm.log_preview_chars
    bash_rules = [*cfg.security.dangerous_bash_patterns, *cfg.security.extra_dangerous_bash_patterns]

    norm = hook_name.lower()
    fpath, cmd, content = _extract_fields(payload)
    session_id = str(payload.get("session_id") or payload.get("transcript_path") or "")

    if "commitmsg" in norm or "commit_msg" in norm:
        msg_text = str(payload.get("message") or payload.get("raw") or "")
        ok_cc, reason_cc = validate_commit_message(msg_text, project_root=project_root)
        record_telemetry(project_root, "HOOK_COMMIT_MSG", hook_name, {"ok": ok_cc, "reason": reason_cc})
        return ok_cc, reason_cc

    if any(k in norm for k in ("pretool", "beforetool")):
        norm_fpath = ""
        if fpath:
            raw_norm = os.path.normpath(fpath.replace("\\", "/")).replace("\\", "/")
            try:
                p_obj = Path(fpath)
                p_res = p_obj.resolve() if p_obj.is_absolute() else (project_root / p_obj).resolve()
                rel_norm = p_res.relative_to(project_root.resolve()).as_posix()
            except Exception:
                rel_norm = raw_norm
            norm_fpath = rel_norm
        if fpath and any(
            prot.rstrip("/") in norm_fpath
            or prot.rstrip("/") in os.path.normpath(fpath.replace("\\", "/")).replace("\\", "/")
            for prot in protected_paths
        ):
            reason = f"Security Veto: AI agents cannot directly edit signed governance file `{fpath}`"
            record_telemetry(project_root, "HOOK_VETO_TAMPER", hook_name, {"file": fpath})
            return False, reason

        for rule in bash_rules:
            try:
                if cmd and re.search(rule.pattern, cmd):
                    record_telemetry(
                        project_root, "HOOK_VETO_BASH", hook_name, {"command": cmd[:log_preview]},
                    )
                    return False, f"Security Veto: {rule.description}"
            except re.error:
                continue

        if cmd and re.search(r"\bgit\b[^;&|]*\bcommit\b", cmd):
            m_msg = re.search(r'''(?:^|\s)-m\s+(?:"([^"]+)"|'([^']+)')''', cmd)
            if m_msg:
                cmsg = m_msg.group(1) or m_msg.group(2) or ""
                ok_cc, reason_cc = validate_commit_message(cmsg, project_root=project_root)
                if not ok_cc:
                    record_telemetry(project_root, "HOOK_VETO_COMMIT_MSG", hook_name, {"reason": reason_cc})
                    return False, f"Conventional Commit Veto: {reason_cc}"
            if (project_root / ".agent-gov").is_dir():
                snap_g = validate_governance(project_root)
                if not snap_g.gatekeeper_passed:
                    record_telemetry(
                        project_root, "HOOK_VETO_GIT_GOV", hook_name, {"reason": snap_g.gatekeeper_reason},
                    )
                    return False, f"Governance Veto before git commit: {snap_g.gatekeeper_reason}"

        if cmd and re.search(r"\bgit\b[^;&|]*\bpush\b", cmd) and (project_root / ".agent-gov").is_dir():
            snap_p = validate_governance(project_root)
            if not snap_p.gatekeeper_passed:
                record_telemetry(
                    project_root, "HOOK_VETO_GIT_PUSH", hook_name, {"reason": snap_p.gatekeeper_reason},
                )
                return False, f"Governance Veto before git push: {snap_p.gatekeeper_reason}"

        if fpath and session_id:
            pid = payload.get("pid") if isinstance(payload.get("pid"), int) else None
            ok_lease, lease_msg = acquire_lease(project_root, fpath, session_id, pid=pid)
            if not ok_lease:
                record_telemetry(
                    project_root, "HOOK_VETO_LEASE", hook_name, {"file": fpath, "session": session_id},
                )
                return False, f"Concurrency Veto: {lease_msg}"

        if content:
            secs = scan_secrets(content, project_root=project_root)
            if secs:
                record_telemetry(
                    project_root, "HOOK_VETO_SECRET", hook_name, {"file": fpath, "finding": secs[0].message},
                )
                return False, f"Security Veto: {secs[0].message} in `{fpath or 'buffer'}`"
            snap = scan_governance(project_root)
            rel_posix = (norm_fpath or fpath.replace("\\", "/")).lstrip("./")
            if rel_posix.endswith((
                ".py",
                ".sh",
                ".bash",
                ".zsh",
                ".yaml",
                ".yml",
                ".toml",
                ".rb",
                ".pl",
                ".r",
            )):
                stripped_buf = re.sub(r"(?m)(?:#|//|--).*$", "", content)
            else:
                stripped_buf = re.sub(r"(?m)(?://|--).*$", "", content)
            for inv in (r for r in snap.rules.values() if r.category == Category.K2_INVARIANT):
                for clause in inv.spec.forbid:
                    globs = clause.effective_paths
                    if rel_posix and globs and not any((fnmatch.fnmatch(rel_posix, g) or fnmatch.fnmatch(
                        rel_posix,
                        g.replace('**/', ''),
                    ) or fnmatch.fnmatch(Path(rel_posix).name, g)) for g in globs):
                        continue
                    if rel_posix and clause.exclude_paths and any(
                        (
                            fnmatch.fnmatch(rel_posix, g)
                            or fnmatch.fnmatch(rel_posix, g.replace("**/", ""))
                        )
                        for g in clause.exclude_paths
                    ):
                        continue
                    if clause.kind in ("call", "pattern", "term"):
                        for pat in (clause.values or ([clause.pattern] if clause.pattern else [])):
                            if clause.kind == "call":
                                rx_str = rf"\b{re.escape(pat)}\s*\("
                            elif clause.kind == "term":
                                rx_str = rf"\b{re.escape(pat)}\b"
                            else:
                                rx_str = pat
                            try:
                                rx = re.compile(rx_str, re.IGNORECASE if clause.kind == "term" else 0)
                            except re.error:
                                continue
                            if rx.search(stripped_buf):
                                default_msg = "Forbidden pattern or primitive detected"
                                msg = (
                                    clause.message
                                    if clause.message != default_msg
                                    else f"`{pat}` is forbidden"
                                )
                                loc = fpath or "buffer"
                                return False, f"Invariant Veto ({inv.rule_id}): {msg} (`{pat}` in `{loc}`)"

        record_telemetry(project_root, "HOOK_ALLOW", hook_name, {"file": fpath})
        return True, "PreToolUse allowed"

    if any(k in norm for k in ("subagentstop", "stop", "afteragent")):
        snap = scan_governance(project_root)
        record_telemetry(
            project_root, "HOOK_GATE_STOP", hook_name, {"passed": snap.gatekeeper_passed},
            semver=snap.version.format(),
        )
        if not snap.gatekeeper_passed:
            return False, f"Gatekeeper blocked {hook_name}: {snap.gatekeeper_reason}"
        return True, f"Verified {snap.version.short_format()}"

    if "sessionstart" in norm:
        if (project_root / ".agent-gov").is_dir():
            idx_path = write_lean_index(project_root)
            idx_text = idx_path.read_text(encoding="utf-8") if idx_path.is_file() else ""
            record_telemetry(project_root, "HOOK_SESSION_START", hook_name, {"lean_index": str(idx_path)})
            return True, idx_text.strip() or "DID-SemVer governance initialized."
        return True, "DID-SemVer ready (no .agent-gov/ yet; run `didsemver init` or `didsemver adopt`)."

    if any(k in norm for k in ("precompact", "precompress")):
        snap = scan_governance(project_root)
        write_lean_index(project_root)
        capture_memory(
            project_root, snap.version.format(), hook_name, "precompact",
            f"Pre-compaction snapshot at {snap.version.short_format()}", {"merkle": snap.merkle_root},
        )
        return True, "Pre-compaction memory & Lean Index anchored"

    record_telemetry(project_root, "HOOK_EVENT", hook_name, {"keys": sorted(payload.keys())})
    return True, f"Recorded {hook_name}"
