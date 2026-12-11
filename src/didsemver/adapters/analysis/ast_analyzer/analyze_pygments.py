from __future__ import annotations

import re
from pathlib import Path

from pygments.token import Comment

from didsemver.adapters.analysis.ast_analyzer.analyze_python import _compile_marker_re
from didsemver.adapters.analysis.ast_analyzer.code_audit_result import CodeAuditResult
from didsemver.adapters.analysis.ast_analyzer.code_finding import CodeFinding
from didsemver.adapters.analysis.ast_analyzer.scan_secrets import scan_secrets
from didsemver.adapters.config import GovConfig, load_config


def _analyze_pygments(path: Path, raw: str, project_root: Path | None = None) -> CodeAuditResult:
    from didsemver.adapters.analysis.lang_detector import extract_universal_symbols, resolve_lexer

    cfg = load_config(project_root) if project_root is not None else GovConfig()
    marker_re = _compile_marker_re(cfg)
    stub_list = [s.strip() for s in [
        *cfg.analysis.stub_markers,
        *cfg.analysis.extra_stub_markers,
    ] if s.strip()]
    stub_pat = "|".join(re.escape(s) for s in stub_list)
    stub_re = re.compile(rf"\b({stub_pat})(?=\b|!|\()") if stub_list else None
    skip_calls = [s.strip() for s in cfg.analysis.skip_test_calls if s.strip()]
    skip_re = re.compile(r"\b(" + "|".join(re.escape(s) for s in skip_calls) + r")\b") if skip_calls else None

    symbols: set[str] = set()
    findings: list[CodeFinding] = []
    chunks: list[str] = []
    lexer, lang = resolve_lexer(path, raw, sniff_bytes=cfg.analysis.binary_sniff_bytes)

    if lexer is not None:
        for ttype, val in lexer.get_tokens(raw):
            if ttype in Comment:
                if marker_re and marker_re.search(val):
                    findings.append(CodeFinding(
                        code="IMPL_MARKER",
                        line=1,
                        message=f"Marker in comment: `{val.strip()[:60]}`",
                    ))
                continue
            chunks.append(val)
    else:
        for idx, line in enumerate(raw.splitlines(), 1):
            for ctok in ("//", "#", "--"):
                if ctok in line:
                    head, comment_part = line.split(ctok, 1)
                    if marker_re and marker_re.search(comment_part):
                        findings.append(CodeFinding(
                            code="IMPL_MARKER",
                            line=idx,
                            message=f"Marker in comment: `{comment_part.strip()[:60]}`",
                        ))
                    chunks.append(head + "\n")
                    break
            else:
                chunks.append(line + "\n")

    symbols.update(extract_universal_symbols(raw, lexer=lexer))

    clean = "".join(chunks)
    for m in re.finditer(
        r"(?:fn|function|func(?:\s*\([^)]*\))?)\s+\w+\s*\([^)]*\)(?:\s*(?:->|:)\s*[^\{\n]+)?\s*\{\s*\}",
        clean,
    ):
        ln = clean[: m.start()].count("\n") + 1
        findings.append(CodeFinding(code="IMPL_STUB", line=ln, message="Empty function body `{}` detected"))
    if stub_re:
        for m in stub_re.finditer(clean):
            ln = clean[: m.start()].count("\n") + 1
            findings.append(CodeFinding(
                code="IMPL_STUB",
                line=ln,
                message="Unimplemented stub macro/error detected",
            ))

    non_import_clean = "\n".join(ln for ln in clean.splitlines() if not re.match(
        r"^\s*(?:import|from|use|require)\b",
        ln,
    ))
    real_assertions = len(re.findall(
        r"(?:\b(?:expect|assert|assert_eq|assert_ne|t\.Fatal|t\.Error)\s*\(|\.should\b)",
        non_import_clean,
    ))
    skipped_matches = list(skip_re.finditer(clean)) if skip_re else []
    skipped = len(skipped_matches)
    for sm in skipped_matches:
        ln = clean[: sm.start()].count("\n") + 1
        findings.append(CodeFinding(code="TEST_SKIPPED", line=ln, message=f"Skipped test `{sm.group(1)}`"))
    findings.extend(scan_secrets(raw, project_root=project_root))
    return CodeAuditResult(
        exists=True, language=lang, symbols_found=symbols, findings=findings, stripped_code=clean,
        real_assertions=real_assertions, skipped_tests=skipped,
    )
