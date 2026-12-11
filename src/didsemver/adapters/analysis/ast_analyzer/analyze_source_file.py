from __future__ import annotations

from pathlib import Path
from typing import Optional

from didsemver.adapters.analysis.ast_analyzer.analyze_gherkin import _analyze_gherkin
from didsemver.adapters.analysis.ast_analyzer.analyze_pygments import _analyze_pygments
from didsemver.adapters.analysis.ast_analyzer.analyze_python import _analyze_python
from didsemver.adapters.analysis.ast_analyzer.code_audit_result import CodeAuditResult
from didsemver.adapters.analysis.ast_analyzer.code_finding import CodeFinding


def analyze_source_file(path: Path, project_root: Optional[Path] = None) -> CodeAuditResult:
    if not path.is_file():
        return CodeAuditResult(exists=False)
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if not raw.strip():
        return CodeAuditResult(exists=True, findings=[CodeFinding(code="IMPL_STUB", line=1, message="Empty source file")])
    if path.suffix in (".py", ".pyi"):
        return _analyze_python(raw, project_root=project_root)
    if path.suffix == ".feature":
        return _analyze_gherkin(raw, project_root=project_root)
    return _analyze_pygments(path, raw, project_root=project_root)
