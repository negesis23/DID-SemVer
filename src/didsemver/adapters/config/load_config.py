from __future__ import annotations

from pathlib import Path

import yaml

from didsemver.adapters.config.gov_config import GovConfig


def load_config(project_root: Path) -> GovConfig:
    gov_dir = project_root / ".agent-gov"
    for fname in ("config.yaml", "config.yml"):
        p = gov_dir / fname
        if p.is_file():
            try:
                data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
                return GovConfig.model_validate(data)
            except Exception:
                return GovConfig()
    jp = gov_dir / "config.json"
    if jp.is_file():
        try:
            return GovConfig.model_validate_json(jp.read_text(encoding="utf-8"))
        except Exception:
            return GovConfig()
    return GovConfig()
