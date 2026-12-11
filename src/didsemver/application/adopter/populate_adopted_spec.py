from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from didsemver.domain.models import Category
from didsemver.domain.topology import resolve_feature_dir


def _populate_adopted_spec(
    project_root: Path,
    domain_info: dict[str, Any],
    verify_cmd: str,
    debt_items: list[dict[str, Any]] | None = None,
) -> None:
    feat = domain_info["feature"]
    _, fdir = resolve_feature_dir(project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name, feat)
    sp = fdir / "SPECS.md"
    if not sp.is_file():
        return
    prefix = feat.removeprefix("FEAT_")[:4] or "ADPT"
    # Extract existing prefix from file if anti-collision adjusted it
    raw = sp.read_text(encoding="utf-8")
    import re
    if m := re.search(r"## \[RULE:\s*([A-Z0-9]+)-01\.1\]", raw):
        prefix = m.group(1)

    block = {
        "target": f"Adopted {feat} legacy module",
        "branch": f"adopt/{feat.lower().replace('_', '-')}",
        "impl": {
            "files": domain_info["impl_files"],
            "tests": domain_info["test_files"],
            "symbols": domain_info["symbols"][:15],
        },
        "verify": {"cmd": verify_cmd if domain_info["test_files"] else ""},
        "ears": [
            f"WHEN {feat} handles existing production requests THEN THE SYSTEM SHALL preserve "
            f"backward-compatible behavior",
        ],
        "potential_risk": {
            "level": (
                "HIGH"
                if any(d.get("code") in ("SECRET_LEAK", "IMPL_STUB") for d in (debt_items or []))
                else ("MEDIUM" if debt_items else "LOW")
            ),
            "summary": f"{len(debt_items or [])} pre-existing legacy finding(s) in {feat}",
            "mitigation": "Quarantined in .agent-gov/LEGACY_DEBT.md; resolve before 0x02-ALP promotion.",
        },
        "constraint": f"Maintain retrofitted {feat} behavior while paying down quarantined legacy debt.",
        "verification": "Bound symbols exist in AST/Lexer and existing tests pass.",
        "citation_tag": f"K3:{prefix}-01.1",
    }
    yaml_str = yaml.safe_dump(block, sort_keys=False).strip()
    new_raw = re.sub(
        r"```yaml didsemver\n.*?\n```", f"```yaml didsemver\n{yaml_str}\n```", raw, count=1, flags=re.DOTALL,
    )
    sp.write_text(new_raw, encoding="utf-8")
