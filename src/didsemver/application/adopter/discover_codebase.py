from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from didsemver.adapters.analysis.ast_analyzer import analyze_source_file
from didsemver.adapters.analysis.lang_detector import is_source_code_file
from didsemver.adapters.config import GovConfig, load_config
from didsemver.application.adopter.detect_profile_and_runner import _detect_profile_and_runner
from didsemver.application.adopter.infer_domain import _infer_domain
from didsemver.application.adopter.is_test_file import _is_test_file
from didsemver.application.generator import _norm_feat


def discover_codebase(project_root: Path) -> Dict[str, Any]:
    cfg = load_config(project_root) if (project_root / ".agent-gov").is_dir() else GovConfig()
    ignore = set(cfg.ignore_dirs) | {".well-known", "docs", "archive"}
    skip_root_files = frozenset(cfg.analysis.skip_root_files)

    source_files: List[str] = [
        p.relative_to(project_root).as_posix()
        for p in sorted(project_root.rglob("*"))
        if is_source_code_file(p, ignore, project_root, max_bytes=cfg.max_file_bytes)
    ]

    profile, verify_cmd = _detect_profile_and_runner(project_root, source_files)
    domains: Dict[str, Dict[str, Any]] = {}
    legacy_debt: List[Dict[str, Any]] = []

    for rel in source_files:
        if Path(rel).name in skip_root_files and not _is_test_file(rel, cfg=cfg):
            continue
        dom = _infer_domain(rel)
        feat_name, _ = _norm_feat(dom)
        bucket = domains.setdefault(feat_name, {
            "feature": feat_name,
            "domain": dom,
            "impl_files": [],
            "test_files": [],
            "symbols": [],
            "languages": set(),
        })
        audit = analyze_source_file(project_root / rel, project_root=project_root)
        bucket["languages"].add(audit.language)
        if _is_test_file(rel, cfg=cfg):
            bucket["test_files"].append(rel)
        else:
            bucket["impl_files"].append(rel)
        for sym in sorted(audit.symbols_found):
            if sym not in bucket["symbols"]:
                bucket["symbols"].append(sym)
        for f in audit.findings:
            legacy_debt.append({
                "feature": feat_name,
                "file": rel,
                "line": f.line,
                "code": f.code,
                "message": f.message,
            })

    domain_list: List[Dict[str, Any]] = []
    for k in sorted(domains):
        d = domains[k]
        d["languages"] = sorted(d["languages"])
        d["symbols"] = d["symbols"][:25]
        domain_list.append(d)

    return {
        "project_root": str(project_root),
        "detected_profile": profile,
        "detected_verify_cmd": verify_cmd,
        "total_files": len(source_files),
        "domains_count": len(domain_list),
        "domains": domain_list,
        "legacy_debt_count": len(legacy_debt),
        "legacy_debt": legacy_debt,
    }
