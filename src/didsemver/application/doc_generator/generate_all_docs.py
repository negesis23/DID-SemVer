from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.application.doc_generator.generate_llms_txt import generate_llms_txt
from didsemver.application.doc_generator.write_agent_card import write_agent_card
from didsemver.domain.models import Category, Stage
from didsemver.domain.narrator import narrate_version
from didsemver.domain.topology import feature_slug
from didsemver.resources.template_renderer import render_template


def _feature_stage(rules: list[Any], default_stage: Stage) -> str:
    if not rules:
        return default_stage.code
    best = max((Stage.from_code(r.enforcement_stage) for r in rules), key=lambda s: s.order)
    return best.code


def generate_all_docs(project_root: Path, receipts: list[dict[str, Any]] | None = None) -> list[str]:
    cfg = load_config(project_root)
    snap = scan_governance(project_root)
    docs_dir = project_root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    created: list[str] = []

    k1 = [r for r in snap.rules.values() if r.category == Category.K1_KERNEL]
    k2 = [r for r in snap.rules.values() if r.category == Category.K2_INVARIANT]
    k3 = [r for r in snap.rules.values() if r.category == Category.K3_DOMAIN]
    dep_edges = sum(len(r.spec.depends) for r in snap.rules.values())
    human_narrative = narrate_version(snap.version, snap=snap, project_root=project_root, mode="narrative")

    feature_nodes: list[dict[str, Any]] = []
    for feat in snap.features:
        f_rules = [r for r in k3 if r.feature == feat]
        bound_files = {fp for r in f_rules for fp in (r.spec.impl.files + r.spec.impl.tests)}
        feature_nodes.append({
            "slug": feature_slug(feat),
            "name": feat,
            "stage": _feature_stage(f_rules, snap.version.stage),
            "rules_count": len(f_rules),
            "files_count": len(bound_files),
            "checks_done": sum(r.checkboxes_done for r in f_rules),
            "checks_total": sum(r.checkboxes_total for r in f_rules),
        })

    dep_links: list[dict[str, str]] = []
    seen_edges = set()
    for r in snap.rules.values():
        from_slug = (
            feature_slug(r.feature)
            if r.feature
            else ("K1" if r.category == Category.K1_KERNEL else "K2")
        )
        for dep_id in r.spec.depends:
            dep_rule = snap.rules.get(dep_id)
            if dep_rule and dep_rule.feature:
                to_slug = feature_slug(dep_rule.feature)
            elif dep_rule and dep_rule.category == Category.K1_KERNEL:
                to_slug = "K1"
            elif dep_rule and dep_rule.category == Category.K2_INVARIANT:
                to_slug = "K2"
            else:
                to_slug = feature_slug(dep_id)
            key = (from_slug, to_slug, dep_id)
            if from_slug != to_slug and key not in seen_edges:
                seen_edges.add(key)
                dep_links.append({"from_slug": from_slug, "to_slug": to_slug, "label": f"depends: {dep_id}"})

    risk_entries = [
        f"- `{r.rule_id}` [Risk: {rk.level}] ({r.feature or r.module}): {rk.summary} — "
        f"*Mitigation*: {rk.mitigation or 'Unmitigated'}"
        for r in snap.rules.values()
        for rk in r.spec.normalized_risks()
    ]
    p_arch = docs_dir / "ARCHITECTURE.md"
    p_arch.write_text(
        render_template(
            "docs/ARCHITECTURE.md.j2",
            now=now,
            profile=snap.profile,
            short_version=snap.version.short_format(),
            full_vector=snap.version.format(),
            human_narrative=human_narrative,
            k1_count=len(k1),
            k2_count=len(k2),
            k3_count=len(k3),
            features_count=len(snap.features),
            dep_edges=dep_edges,
            feature_nodes=feature_nodes,
            dep_links=dep_links,
            risk_entries=risk_entries,
        ),
        encoding="utf-8",
    )
    created.append(str(p_arch))

    contract_names = (
        "CONTRACT.md", "API_CONTRACT.md", "DESIGN.md", "CLI_CONTRACT.md", "DATA_CONTRACT.md",
        "EVAL_MATRIX.md", "STATE_MACHINE.md", "TICK_BUDGET.md", "HARDWARE_CONTRACT.md", "TIMING_BUDGET.md",
    )
    feature_sections = []
    for feat in snap.features:
        fdir = project_root / ".agent-gov" / "03_DOMAIN_TOPOLOGY" / feat
        contracts = [
            (fdir / cn).read_text(encoding="utf-8").strip()
            for cn in contract_names
            if (fdir / cn).exists()
        ]
        feat_rule_specs = [
            {
                "rule_id": r.rule_id,
                "title": r.title,
                "enforcement_stage": r.enforcement_stage,
                "version_weight": r.version_weight,
                "semantic_label": r.semantic_label,
                "constraint": r.spec.constraint,
                "ears": list(r.spec.ears),
                "impl_files": list(r.spec.impl.files),
                "impl_tests": list(r.spec.impl.tests),
                "impl_symbols": list(r.spec.impl.symbols),
                "verify_cmd": r.spec.verify.cmd,
                "checkboxes_done": r.checkboxes_done,
                "checkboxes_total": r.checkboxes_total,
            }
            for r in k3
            if r.feature == feat
        ]
        feature_sections.append({"feature": feat, "rules": feat_rule_specs, "contracts": contracts})
    p_iface = docs_dir / "INTERFACE_REFERENCE.md"
    p_iface.write_text(
        render_template(
            "docs/INTERFACE_REFERENCE.md.j2",
            profile=snap.profile,
            short_version=snap.version.short_format(),
            feature_sections=feature_sections,
        ),
        encoding="utf-8",
    )
    created.append(str(p_iface))

    p_inv = docs_dir / "ARCH_INVARIANTS.md"
    p_inv.write_text(
        render_template(
            "docs/ARCH_INVARIANTS.md.j2",
            gatekeeper_reason=snap.gatekeeper_reason,
            rows=[
                {
                    "rule_id": r.rule_id,
                    "module": r.module,
                    "enforcement_stage": r.enforcement_stage,
                    "version_weight": r.version_weight,
                    "constraint_short": (r.spec.constraint or r.spec.target).replace("|", "\\|")[
                        :cfg.telemetry.doc_preview_chars
                    ],
                }
                for r in k2
            ],
        ),
        encoding="utf-8",
    )
    created.append(str(p_inv))

    p_sub = docs_dir / "SUBAGENT_CATALOG.md"
    p_sub.write_text(
        render_template(
            "docs/SUBAGENT_CATALOG.md.j2",
            rows=[
                {
                    "subagent_id": rc.get("subagent_id"),
                    "feature": rc.get("feature"),
                    "role": rc.get("role"),
                    "status": rc.get("status"),
                    "capsule_hash": rc.get("capsule_hash"),
                    "summary_short": str(rc.get("output_summary", ""))[:cfg.telemetry.doc_constraint_chars],
                }
                for rc in (receipts or [])
            ],
        ),
        encoding="utf-8",
    )
    created.append(str(p_sub))

    created.extend(generate_llms_txt(project_root, snap=snap))
    created.append(str(write_agent_card(project_root, snap=snap)))
    return created
