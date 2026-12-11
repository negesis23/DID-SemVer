from __future__ import annotations

from pathlib import Path

import yaml

from didsemver.adapters.config.gov_config import GovConfig


def save_config(project_root: Path, cfg: GovConfig) -> Path:
    gov_dir = project_root / ".agent-gov"
    gov_dir.mkdir(parents=True, exist_ok=True)
    p = gov_dir / "config.yaml"
    p.write_text(yaml.safe_dump(cfg.model_dump(), sort_keys=False), encoding="utf-8")
    return p
