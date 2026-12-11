from __future__ import annotations

import re
from pathlib import Path

from didsemver.adapters.analysis.ast_analyzer import CodeAuditResult, analyze_source_file, scan_secrets
from didsemver.adapters.security.hasher import iter_source_files
from didsemver.domain.gates.gate_context import GateContext
from didsemver.domain.gates.inactive_features import _inactive_features
from didsemver.domain.gates.match_globs import _match_globs
from didsemver.domain.gates.safe_rel import _safe_rel
from didsemver.domain.gates.v import _v
from didsemver.domain.models import Category, Stage, Violation
from didsemver.domain.topology import discover_feature_dirs


def _check_alp(ctx: GateContext) -> list[Violation]:
    out: list[Violation] = []
    inactive = _inactive_features(ctx.root)
    k2 = [r for r in ctx.rules.values() if r.category == Category.K2_INVARIANT]
    root_res = ctx.root.resolve()

    audit_cache: dict[Path, CodeAuditResult] = {}
    scanned_paths: set[Path] = set()

    def _get_audit(sp: Path) -> CodeAuditResult | None:
        if not sp.is_file() or sp.is_symlink():
            return None
        if sp.stat().st_size > ctx.cfg.max_file_bytes:
            return None
        if sp not in audit_cache:
            audit_cache[sp] = analyze_source_file(sp, project_root=ctx.root)
        return audit_cache[sp]

    for rule in ctx.rules.values():
        if rule.category != Category.K3_DOMAIN or rule.feature in inactive:
            continue
        for rel in [*rule.spec.impl.files, *rule.spec.impl.tests]:
            sp = _safe_rel(ctx.root, rel)
            if sp is None:
                continue
            audit = _get_audit(sp)
            if not audit:
                continue
            if sp not in scanned_paths:
                scanned_paths.add(sp)
                for f in audit.findings:
                    if f.code in ("SECRET_LEAK", "TEST_TAUTOLOGY", "TEST_SKIPPED"):
                        out.append(_v(
                            f.code,
                            Stage.ALP,
                            f"`{rel}`: {f.message}",
                            rule,
                            file=str(sp),
                            line=f.line,
                        ))
                if audit.skipped_tests > 0 and not any(f.code == "TEST_SKIPPED" for f in audit.findings):
                    out.append(_v(
                        "TEST_SKIPPED",
                        Stage.ALP,
                        f"`{rel}`: {audit.skipped_tests} skipped test(s) detected",
                        rule,
                        file=str(sp),
                    ))
        for t_rel in rule.spec.impl.tests:
            tp = _safe_rel(ctx.root, t_rel)
            if tp:
                ta = _get_audit(tp)
                if ta and ta.real_assertions < 1:
                    out.append(_v(
                        "TEST_NO_ASSERTIONS",
                        Stage.ALP,
                        f"Test file `{t_rel}` has 0 real assertions",
                        rule,
                        file=str(tp),
                    ))

    for sp in iter_source_files(ctx.root, ctx.cfg):
        sp_res = sp.resolve()
        if sp_res not in scanned_paths:
            audit = _get_audit(sp_res)
            if audit:
                scanned_paths.add(sp_res)
                rel = sp_res.relative_to(root_res).as_posix()
                for f in audit.findings:
                    if f.code == "SECRET_LEAK":
                        out.append(_v(
                            f.code,
                            Stage.ALP,
                            f"`{rel}`: {f.message}",
                            file=str(sp_res),
                            line=f.line,
                        ))

    k3_dir = ctx.root / ".agent-gov" / Category.K3_DOMAIN.value
    spec_files: list[Path] = []
    for feat_key, (_fdir, mds) in discover_feature_dirs(k3_dir).items():
        if feat_key not in inactive:
            spec_files.extend(mds)

    for inv in k2:
        for clause in inv.spec.forbid:
            targets: list[Path] = []
            if clause.scope in ("source", "all"):
                targets.extend(sorted(scanned_paths))
            if clause.scope in ("spec", "all") and (clause.effective_paths or clause.kind == "term"):
                targets.extend(spec_files)

            seen_t: set[Path] = set()
            for sp in targets:
                if sp in seen_t or not sp.is_file():
                    continue
                seen_t.add(sp)
                try:
                    rel_posix = sp.resolve().relative_to(root_res).as_posix()
                except ValueError:
                    continue
                if clause.effective_paths and not _match_globs(rel_posix, clause.effective_paths):
                    continue
                if clause.exclude_paths and _match_globs(rel_posix, clause.exclude_paths):
                    continue

                if clause.kind == "secrets":
                    raw_txt = sp.read_text(encoding="utf-8", errors="ignore")
                    existing_lines = {
                        v.line_no for v in out if v.source_file == str(sp) and v.code == "SECRET_LEAK"
                    }
                    for sf in scan_secrets(raw_txt, project_root=ctx.root):
                        if sf.line not in existing_lines:
                            out.append(_v(
                                "INV_SECRET",
                                Stage.ALP,
                                f"{inv.rule_id}: {sf.message} in `{rel_posix}`",
                                inv,
                                file=str(sp),
                                line=sf.line,
                            ))
                elif clause.kind in ("call", "pattern", "term"):
                    text_to_scan = sp.read_text(
                        encoding="utf-8", errors="ignore",
                    ) if sp in spec_files else (
                        audit_cache[sp].stripped_code
                        if sp in audit_cache
                        else sp.read_text(
                        encoding="utf-8",
                        errors="ignore",
                    ))
                    pats = clause.values or ([clause.pattern] if clause.pattern else [])
                    for pat in pats:
                        if clause.kind == "call":
                            rx_str = rf"\b{re.escape(pat)}\s*\("
                        elif clause.kind == "term":
                            rx_str = rf"\b{re.escape(pat)}\b"
                        else:
                            rx_str = pat
                        try:
                            rx = re.compile(rx_str, re.IGNORECASE if clause.kind == "term" else 0)
                        except re.error as exc:
                            out.append(_v(
                                "REGEX_INVALID",
                                Stage.ALP,
                                f"{inv.rule_id} invalid regex `{pat}`: {exc}",
                                inv,
                            ))
                            continue
                        if rx.search(text_to_scan):
                            default_msg = "Forbidden pattern or primitive detected"
                            msg = (
                                clause.message
                                if clause.message != default_msg
                                else f"{inv.rule_id} forbids `{pat}` in `{rel_posix}`"
                            )
                            out.append(_v(
                                "INV_FORBID",
                                Stage.ALP,
                                f"{inv.rule_id}: {msg} (`{pat}` in `{rel_posix}`)",
                                inv,
                                file=str(sp),
                            ))

        for req_c in inv.spec.require:
            if not req_c.when_term or not req_c.then_term:
                continue
            globs = [*req_c.files, *req_c.paths]
            for sp in spec_files:
                try:
                    rel_posix = sp.resolve().relative_to(root_res).as_posix()
                except ValueError:
                    continue
                if globs and not _match_globs(rel_posix, globs):
                    continue
                txt = sp.read_text(encoding="utf-8", errors="ignore")
                if re.search(
                    rf"\b{re.escape(req_c.when_term)}\b", txt, re.IGNORECASE,
                ) and not re.search(re.escape(req_c.then_term), txt, re.IGNORECASE):
                    msg = req_c.message or (
                        f"{inv.rule_id}: `{rel_posix}` mentions `{req_c.when_term}` "
                        f"without required `{req_c.then_term}`"
                    )
                    out.append(_v("INV_REQUIRE", Stage.ALP, msg, inv, file=str(sp)))

    for rule in ctx.rules.values():
        if rule.feature in inactive:
            continue
        for rsk in rule.spec.normalized_risks():
            if rsk.level in ("HIGH", "CRITICAL"):
                has_mit = bool(rsk.mitigation.strip() or rule.spec.verification.strip())
                if not has_mit:
                    out.append(_v(
                        "RISK_UNMITIGATED",
                        Stage.ALP,
                        (
                            f"{rule.rule_id}: {rsk.level} potential_risk `{rsk.summary[:50]}` "
                            "requires explicit `mitigation` or `verification`"
                        ),
                        rule,
                    ))
    return out
