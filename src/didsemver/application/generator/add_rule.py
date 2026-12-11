from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from didsemver.domain.models import Category
from didsemver.domain.topology import resolve_feature_dir
from didsemver.resources.template_renderer import render_template


def add_rule(
    project_root: Path,
    feature_name: str,
    rule_id: str,
    title: str,
    target: str = "",
    files: Optional[List[str]] = None,
    tests: Optional[List[str]] = None,
    symbols: Optional[List[str]] = None,
    verify_cmd: str = "",
    potential_risk: Any = None,
    spec_file: str = "SPECS.md",
) -> Dict[str, Any]:
    feat, fdir = resolve_feature_dir(project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name, feature_name)
    if not fdir.is_dir():
        return {"ok": False, "error": f"Feature `{feat}` not found. Run `didsemver add-feature {feat}` first."}
    rid = rule_id.strip().upper()
    sp = (fdir / spec_file).resolve()
    if fdir.resolve() not in sp.parents and sp != fdir.resolve():
        return {"ok": False, "error": f"Unsafe spec_file `{spec_file}` escapes feature directory"}
    sp.parent.mkdir(parents=True, exist_ok=True)
    if not sp.is_file():
        sp.write_text(render_template("artifacts/RULE_HEADER.md.j2", feature=feat), encoding="utf-8")
    block: Dict[str, Any] = {
        "target": target or title,
        "impl": {"files": files or [], "tests": tests or [], "symbols": symbols or []},
        "verify": {"cmd": verify_cmd},
        "constraint": f"Satisfy {title} with real verified implementation.",
        "citation_tag": f"K3:{rid}",
    }
    if potential_risk:
        block["potential_risk"] = potential_risk
    section = render_template(
        "artifacts/RULE_BLOCK.md.j2",
        rule_id=rid,
        title=title.strip(),
        yaml_str=yaml.safe_dump(block, sort_keys=False).strip(),
    )
    sp.write_text(sp.read_text(encoding="utf-8") + section, encoding="utf-8")
    return {"ok": True, "feature": feat, "rule_id": rid, "file": str(sp)}
