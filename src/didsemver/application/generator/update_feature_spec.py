from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from didsemver.domain.models import Category
from didsemver.domain.topology import resolve_feature_dir


def update_feature_spec(
    project_root: Path,
    feature_name: str,
    rule_id: str | None = None,
    files: list[str] | None = None,
    tests: list[str] | None = None,
    symbols: list[str] | None = None,
    verify_cmd: str | None = None,
    constraint: str | None = None,
    verification: str | None = None,
    depends: list[str] | None = None,
    ears: list[str] | None = None,
    branch: str | None = None,
    issue: str | None = None,
    potential_risk: Any = None,
    check_specs: bool = False,
    spec_file: str = "SPECS.md",
) -> dict[str, Any]:
    """Programmatically update a FEAT_* spec YAML block and checkboxes without manual file editing."""
    feat, fdir = resolve_feature_dir(project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name, feature_name)
    if not fdir.is_dir():
        return {"ok": False, "error": f"Feature `{feat}` not found."}
    sp = (fdir / spec_file).resolve()
    if fdir.resolve() not in sp.parents and sp != fdir.resolve():
        return {"ok": False, "error": f"Unsafe spec_file `{spec_file}` escapes feature directory"}
    if not sp.is_file():
        return {"ok": False, "error": f"Spec file `{spec_file}` not found in `{feat}`"}

    raw = sp.read_text(encoding="utf-8")
    pattern = re.compile(r"(## \[RULE:\s*([A-Z0-9_.-]+)\][^\n]*\n```yaml didsemver\n)(.*?)(\n```)", re.DOTALL)
    updated_rid = None

    def _repl(m: re.Match) -> str:
        nonlocal updated_rid
        rid = m.group(2).strip()
        if rule_id and rid.upper() != rule_id.strip().upper():
            return m.group(0)
        if updated_rid is not None:
            return m.group(0)
        data = yaml.safe_load(m.group(3)) or {}
        if not isinstance(data, dict):
            data = {}
        raw_impl = data.get("impl")
        impl: dict[str, Any] = raw_impl if isinstance(raw_impl, dict) else {}
        if files is not None:
            impl["files"] = list(files)
        if tests is not None:
            impl["tests"] = list(tests)
        if symbols is not None:
            impl["symbols"] = list(symbols)
        if any(x is not None for x in (files, tests, symbols)):
            data["impl"] = impl
        if verify_cmd is not None:
            raw_ver = data.get("verify")
            ver: dict[str, Any] = raw_ver if isinstance(raw_ver, dict) else {}
            ver["cmd"] = verify_cmd
            data["verify"] = ver
        if constraint is not None:
            data["constraint"] = constraint
        if verification is not None:
            data["verification"] = verification
        if depends is not None:
            data["depends"] = list(depends)
        if ears is not None:
            data["ears"] = list(ears)
        if branch is not None:
            data["branch"] = branch
        if issue is not None:
            data["issue"] = issue
        if potential_risk is not None:
            data["potential_risk"] = potential_risk
        updated_rid = rid
        dumped = yaml.safe_dump(data, sort_keys=False).strip()
        return f"{m.group(1)}{dumped}{m.group(4)}"

    new_raw = pattern.sub(_repl, raw)
    if updated_rid is None:
        return {"ok": False, "error": f"No matching `yaml didsemver` rule block found in `{sp.name}`"}
    if check_specs:
        new_raw = re.sub(r"(?m)^- \[ \] ", "- [x] ", new_raw)
    sp.write_text(new_raw, encoding="utf-8")
    return {
        "ok": True, "feature": feat, "rule_id": updated_rid, "file": str(sp), "checked_specs": check_specs,
    }
