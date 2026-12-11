from __future__ import annotations

import ast
import io
import re
import tokenize
from pathlib import Path

from didsemver.adapters.analysis.ast_analyzer.callee_name import _callee_name
from didsemver.adapters.analysis.ast_analyzer.code_audit_result import CodeAuditResult
from didsemver.adapters.analysis.ast_analyzer.code_finding import CodeFinding
from didsemver.adapters.analysis.ast_analyzer.is_tautology import _is_tautology
from didsemver.adapters.analysis.ast_analyzer.scan_secrets import scan_secrets
from didsemver.adapters.config import GovConfig, load_config


def _compile_marker_re(cfg: GovConfig) -> re.Pattern[str] | None:
    markers = [m.strip() for m in [*cfg.analysis.todo_markers, *cfg.analysis.extra_todo_markers] if m.strip()]
    if not markers:
        return None
    joined = "|".join(re.escape(m) for m in markers)
    return re.compile(rf"\b({joined})\b")


def _analyze_python(raw: str, project_root: Path | None = None) -> CodeAuditResult:
    cfg = load_config(project_root) if project_root is not None else GovConfig()
    marker_re = _compile_marker_re(cfg)
    skip_decs = tuple(d.lower() for d in cfg.analysis.skip_test_decorators)
    exempt_decs = tuple(d.lower() for d in cfg.analysis.exempt_stub_decorators)
    skip_calls = set(cfg.analysis.skip_test_calls)
    stub_markers = set(cfg.analysis.stub_markers) | set(cfg.analysis.extra_stub_markers)

    try:
        tree = ast.parse(raw)
    except SyntaxError as exc:
        return CodeAuditResult(
            exists=True,
            language="python",
            findings=[CodeFinding(
                code="IMPL_SYNTAX",
                line=exc.lineno or 1,
                message=f"SyntaxError: {exc.msg}",
            )],
        )

    symbols: set[str] = set()
    findings: list[CodeFinding] = []
    real_assertions = 0
    skipped_tests = 0

    def _visit_fn(fn: ast.FunctionDef | ast.AsyncFunctionDef, prefix: str = "") -> None:
        nonlocal real_assertions, skipped_tests
        qname = f"{prefix}.{fn.name}" if prefix else fn.name
        symbols.add(fn.name)
        symbols.add(qname)

        decs = [_callee_name(d.func if isinstance(d, ast.Call) else d).lower() for d in fn.decorator_list]
        if any(w in d for d in decs for w in skip_decs):
            skipped_tests += 1
            findings.append(CodeFinding(
                code="TEST_SKIPPED",
                line=fn.lineno,
                message=f"Skipped test `{qname}`",
            ))

        exempt = any(w in d for d in decs for w in exempt_decs)
        body = [
            s for s in fn.body
            if not (
                isinstance(s, ast.Expr)
                and isinstance(s.value, ast.Constant)
                and isinstance(s.value.value, str)
            )
        ]
        if not exempt:
            is_empty = not body or all(
                isinstance(s, ast.Pass)
                or (
                    isinstance(s, ast.Expr)
                    and isinstance(s.value, ast.Constant)
                    and s.value.value is Ellipsis
                )
                for s in body
            )
            if is_empty:
                findings.append(CodeFinding(
                    code="IMPL_STUB",
                    line=fn.lineno,
                    message=f"Empty stub function `{qname}`",
                ))
            elif len(body) == 1 and isinstance(body[0], ast.Raise):
                exc_node = body[0].exc
                exc_target = (
                    exc_node.func if isinstance(exc_node, ast.Call) else (exc_node or ast.Name(id=""))
                )
                exc_name = _callee_name(exc_target)
                if any(sm in exc_name for sm in stub_markers):
                    findings.append(CodeFinding(
                        code="IMPL_STUB",
                        line=fn.lineno,
                        message=f"Unimplemented `{exc_name}` in `{qname}`",
                    ))

    def _walk_scope(stmts: list[ast.stmt], prefix: str = "") -> None:
        for node in stmts:
            if isinstance(node, ast.ClassDef):
                cname = f"{prefix}.{node.name}" if prefix else node.name
                symbols.add(node.name)
                symbols.add(cname)
                _walk_scope(node.body, cname)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                _visit_fn(node, prefix)
            elif isinstance(node, (ast.If, ast.Try, ast.With, ast.AsyncWith)):
                for attr in ("body", "orelse", "finalbody"):
                    sub = getattr(node, attr, None)
                    if isinstance(sub, list):
                        _walk_scope(sub, prefix)

    _walk_scope(tree.body)

    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            if _is_tautology(node.test):
                findings.append(CodeFinding(
                    code="TEST_TAUTOLOGY",
                    line=node.lineno,
                    message="Tautological assertion (`assert True` / `x == x`)",
                ))
            else:
                real_assertions += 1
        elif isinstance(node, ast.Call):
            cname = _callee_name(node.func)
            if cname.startswith(("self.assert", "pytest.raises", "pytest.warns")):
                real_assertions += 1
            elif cname in skip_calls:
                skipped_tests += 1
                findings.append(CodeFinding(
                    code="TEST_SKIPPED",
                    line=node.lineno,
                    message=f"Skipped test call `{cname}`",
                ))

    stripped_tokens: list[str] = []
    _tq = (chr(34) * 3, chr(39) * 3)
    try:
        for tok in tokenize.generate_tokens(io.StringIO(raw).readline):
            if tok.type == tokenize.COMMENT:
                if marker_re and marker_re.search(tok.string):
                    findings.append(CodeFinding(
                        code="IMPL_MARKER",
                        line=tok.start[0],
                        message=f"Unresolved marker: `{tok.string.strip()[:60]}`",
                    ))
                continue
            if tok.type == tokenize.STRING and tok.string.startswith(_tq):
                continue
            stripped_tokens.append(tok.string)
        stripped_code = " ".join(stripped_tokens)
    except tokenize.TokenError:
        stripped_code = raw
    code_lines = stripped_code.splitlines()

    findings.extend(scan_secrets(raw, project_root=project_root))
    return CodeAuditResult(
        exists=True, language="python", symbols_found=symbols, findings=findings,
        stripped_code="\n".join(code_lines), real_assertions=real_assertions, skipped_tests=skipped_tests,
    )
