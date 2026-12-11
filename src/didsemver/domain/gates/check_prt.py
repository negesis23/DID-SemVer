from __future__ import annotations

from didsemver.adapters.analysis.ast_analyzer import analyze_source_file
from didsemver.domain.gates.gate_context import GateContext
from didsemver.domain.gates.inactive_features import _inactive_features
from didsemver.domain.gates.load_feature_meta import _load_feature_meta
from didsemver.domain.gates.safe_rel import _safe_rel
from didsemver.domain.gates.v import _v
from didsemver.domain.models import Category, Stage, Violation


def _check_prt(ctx: GateContext) -> list[Violation]:
    out: list[Violation] = []
    feat_meta = _load_feature_meta(ctx.root)
    inactive = _inactive_features(ctx.root)
    checked_delta: set[str] = set()

    for rule in ctx.rules.values():
        if rule.category != Category.K3_DOMAIN or rule.feature in inactive:
            continue
        needs_impl = (
            rule.rule_id.endswith("-01.1") or bool(rule.spec.impl.symbols) or bool(rule.spec.impl.tests)
        )
        if not rule.spec.impl.files and needs_impl:
            out.append(_v(
                "IMPL_UNBOUND",
                Stage.PRT,
                f"{rule.rule_id} at stage >= {ctx.target_stage.value} must declare `impl.files`",
                rule,
            ))
            continue

        found_syms: set[str] = set()
        for _is_test, rel_list in ((False, rule.spec.impl.files), (True, rule.spec.impl.tests)):
            for rel in rel_list:
                sp = _safe_rel(ctx.root, rel)
                if sp is None:
                    out.append(_v(
                        "PATH_TRAVERSAL",
                        Stage.PRT,
                        f"Unsafe path `{rel}` escapes project root",
                        rule,
                    ))
                    continue
                if sp.is_file() and sp.stat().st_size > ctx.cfg.max_file_bytes:
                    out.append(_v(
                        "FILE_TOO_LARGE",
                        Stage.PRT,
                        f"`{rel}` exceeds max_file_bytes ({ctx.cfg.max_file_bytes})",
                        rule,
                        file=str(sp),
                    ))
                    continue
                audit = analyze_source_file(sp, project_root=ctx.root)
                if not audit.exists:
                    out.append(_v(
                        "IMPL_MISSING",
                        Stage.PRT,
                        f"Missing bound file `{rel}` in {rule.rule_id}",
                        rule,
                    ))
                    continue
                for f in audit.findings:
                    if f.code in ("IMPL_SYNTAX", "IMPL_STUB", "IMPL_MARKER"):
                        out.append(_v(
                            f.code,
                            Stage.PRT,
                            f"`{rel}`: {f.message}",
                            rule,
                            file=str(sp),
                            line=f.line,
                        ))
                found_syms.update(audit.symbols_found)

        for sym in rule.spec.impl.symbols:
            if sym not in found_syms and sym.split(".")[-1] not in found_syms:
                out.append(_v(
                    "SYMBOL_MISSING",
                    Stage.PRT,
                    f"Symbol `{sym}` not found in AST/Lexer of bound implementation files",
                    rule,
                ))

        if rule.feature and rule.feature in feat_meta and rule.feature not in checked_delta:
            checked_delta.add(rule.feature)
            base = feat_meta[rule.feature].get("baseline_source_merkle", "")
            if base and ctx.source_merkle == base:
                out.append(_v(
                    "NO_CODE_DELTA",
                    Stage.PRT,
                    f"{rule.feature} source Merkle unchanged since add-feature",
                    rule,
                ))
    return out
