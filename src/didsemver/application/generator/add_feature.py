from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from didsemver.adapters.config import load_config, load_profiles
from didsemver.adapters.security.hasher import compute_source_merkle
from didsemver.application.generator.existing_k2_rule_ids import _existing_k2_rule_ids
from didsemver.application.generator.jinja_env import _jinja_env
from didsemver.application.generator.norm_feat import _norm_feat
from didsemver.application.generator.record_feature_baseline import _record_feature_baseline
from didsemver.application.generator.unique_prefix import _unique_prefix
from didsemver.application.generator.update_feature_spec import update_feature_spec
from didsemver.domain.models import Category


def add_feature(
    project_root: Path,
    feature_name: str,
    force: bool = False,
    files: list[str] | None = None,
    tests: list[str] | None = None,
    symbols: list[str] | None = None,
    verify_cmd: str = "",
    constraint: str = "",
    verification: str = "",
    depends: list[str] | None = None,
    ears: list[str] | None = None,
    branch: str = "",
    issue: str = "",
    potential_risk: Any = None,
) -> list[str]:
    feat, clean = _norm_feat(feature_name)
    prefix = _unique_prefix(project_root, feat, clean)
    slug = clean.lower().replace("_", "-")
    cfg = load_config(project_root)
    prof = load_profiles().get(cfg.profile) or load_profiles()["generic"]
    feat_dir = project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name / feat
    feat_dir.mkdir(parents=True, exist_ok=True)

    k2_ids = _existing_k2_rule_ids(project_root)
    spec_deps = [x for x in ("SEC-01.1", "SEC-02.1", "INV-02.1") if x in k2_ids] or k2_ids[:2]
    contract_deps = [x for x in ("SEC-01.1", "INV-02.1") if x in k2_ids] or k2_ids[:1]

    env = _jinja_env()
    ctx = {
        "feature": feat,
        "prefix": prefix,
        "slug": slug,
        "depends_list": json.dumps(spec_deps),
        "contract_depends_list": json.dumps(contract_deps),
    }
    created: list[str] = []

    file_map = {
        "SPECS.md": "feature/SPECS.md.j2",
        prof.contract_file: "feature/CONTRACT.md.j2",
        "DESIGN.md": "feature/DESIGN.md.j2",
        "TASKS.md": "feature/TASKS.md.j2",
        "EDGE_CASES.md": "feature/EDGE_CASES.md.j2",
        "VERIFICATION_MATRIX.md": "feature/VERIFICATION_MATRIX.md.j2",
    }
    files_to_render = list(dict.fromkeys([*prof.required_files, "TASKS.md"]))
    contract_idx = 1
    for req in files_to_render:
        tpl_name = file_map.get(req, "feature/CONTRACT.md.j2")
        cnum = f"02.{contract_idx}"
        if tpl_name == "feature/CONTRACT.md.j2":
            contract_idx += 1
        out_path = feat_dir / req
        if force or not out_path.exists():
            out_path.write_text(
                env.get_template(tpl_name).render(**ctx, contract_name=req, contract_num=cnum),
                encoding="utf-8",
            )
            created.append(str(out_path))

    if any([
        files,
        tests,
        symbols,
        verify_cmd,
        constraint,
        verification,
        depends,
        ears,
        branch,
        issue,
        potential_risk,
    ]):
        update_feature_spec(
            project_root,
            feat,
            files=files,
            tests=tests,
            symbols=symbols,
            verify_cmd=verify_cmd or None,
            constraint=constraint or None,
            verification=verification or None,
            depends=depends,
            ears=ears,
            branch=branch or None,
            issue=issue or None,
            potential_risk=potential_risk,
        )
    _record_feature_baseline(project_root, feat, compute_source_merkle(project_root, cfg), force=force)
    return created
