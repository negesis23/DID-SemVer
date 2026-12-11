from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.ast_analyzer.code_audit_result import CodeAuditResult
from didsemver.adapters.analysis.ast_analyzer.code_finding import CodeFinding
from didsemver.adapters.analysis.ast_analyzer.scan_secrets import scan_secrets


def _analyze_gherkin(raw: str, project_root: Path | None = None) -> CodeAuditResult:
    findings: list[CodeFinding] = []
    symbols: set[str] = set()
    has_feature = False
    scenarios = 0
    then_steps = 0
    for _idx, ln in enumerate(raw.splitlines(), 1):
        s = ln.strip()
        if s.startswith("Feature:"):
            has_feature = True
            symbols.add(s.split(":", 1)[1].strip())
        elif s.startswith(("Scenario:", "Scenario Outline:")):
            scenarios += 1
            symbols.add(s.split(":", 1)[1].strip())
        elif s.startswith(("Then ", "And ", "But ")):
            if s.startswith("Then "):
                then_steps += 1
    if not has_feature:
        findings.append(CodeFinding(
            code="IMPL_SYNTAX",
            line=1,
            message="Gherkin .feature missing `Feature:` header",
        ))
    if scenarios < 1:
        findings.append(CodeFinding(
            code="IMPL_STUB",
            line=1,
            message="Gherkin .feature has 0 `Scenario:` blocks",
        ))
    findings.extend(scan_secrets(raw, project_root=project_root))
    return CodeAuditResult(
        exists=True, language="gherkin", symbols_found=symbols, findings=findings, stripped_code=raw,
        real_assertions=then_steps,
    )
