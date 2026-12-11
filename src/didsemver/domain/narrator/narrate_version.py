from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from didsemver.adapters.config import GovConfig, load_config
from didsemver.domain.models.did_sem_ver import DidSemVer
from didsemver.domain.models.governance_snapshot import GovernanceSnapshot
from didsemver.domain.narrator.join_natural import join_natural
from didsemver.domain.narrator.load_lexicon import load_lexicon


def _pick_variant(options: Any, seed: str, fallback: str = "") -> str:
    if isinstance(options, str):
        return options
    if isinstance(options, list) and options:
        idx = int(hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8], 16) % len(options)
        return str(options[idx])
    return fallback


def narrate_version(
    ver: DidSemVer,
    snap: GovernanceSnapshot | None = None,
    project_root: Path | None = None,
    lang: str | None = None,
    mode: str | None = None,
) -> str:
    cfg = load_config(project_root) if project_root is not None else GovConfig()
    eff_lang = (lang or cfg.narrator.default_lang or "en").lower()
    eff_mode = (mode or cfg.narrator.default_mode or "narrative").lower()
    max_inline = max(1, cfg.narrator.max_inline_items)
    include_ids = cfg.narrator.include_rule_ids

    lex_all = load_lexicon(
        project_root=project_root,
        override_rel_path=cfg.narrator.lexicon_override_path,
        inline_override=cfg.narrator.custom_lexicon,
    )
    lex = lex_all.get(eff_lang) or lex_all.get("en") or {}
    stages_map: dict[str, Any] = lex.get("stages") or {}
    verbs_map: dict[str, Any] = lex.get("semantic_verbs") or {}
    connectors: dict[str, str] = lex.get("connectors") or {}
    phrases: dict[str, str] = lex.get("phrases") or {}

    and_word = connectors.get("and", "and")
    seed_base = f"{ver.format()}:{ver.ast_proof}"

    stage_intro = _pick_variant(stages_map.get(ver.stage.code), f"{seed_base}:stage", ver.stage.label)
    verb_key = "breaking" if ver.breaking else ver.semantic_label.lower()
    semantic_verb = _pick_variant(
        verbs_map.get(verb_key) or verbs_map.get("default"),
        f"{seed_base}:verb",
        "updates governed artifacts",
    )

    # Enrich K3 citations and feature scopes from GovernanceSnapshot if available
    rules = snap.rules if snap is not None else {}
    features_found: list[str] = []
    spec_labels: list[str] = []
    for rid in ver.k3_citations:
        if rid == "NONE":
            continue
        node = rules.get(rid)
        if node is not None:
            if node.feature and node.feature not in features_found:
                features_found.append(node.feature)
            title = (node.title or "").strip()
            if title and include_ids:
                spec_labels.append(f"{title} ({rid})")
            elif title:
                spec_labels.append(title)
            else:
                spec_labels.append(rid)
        else:
            spec_labels.append(rid)

    if not features_found and snap is not None and snap.features:
        features_found = list(snap.features)

    # Enrich K2 invariants
    inv_labels: list[str] = []
    for rid in ver.k2_citations:
        if rid == "NONE":
            continue
        node = rules.get(rid)
        if node is not None and node.title:
            inv_labels.append(f"{node.title} ({rid})" if include_ids else node.title)
        else:
            inv_labels.append(rid)

    scope_clause = ""
    if features_found:
        feat_str = join_natural(
            features_found, and_word=and_word, max_inline=3, additional_singular="1 other module",
            additional_plural="{count} other modules",
        )
        scope_clause = " " + phrases.get("across_features", "across {features}").format(features=feat_str)

    spec_clause = ""
    if spec_labels:
        spec_str = join_natural(
            spec_labels,
            and_word=and_word,
            max_inline=max_inline,
            additional_singular=connectors.get("additional_singular", "1 additional specification"),
            additional_plural=connectors.get("additional_plural", "{count} additional specifications"),
        )
        spec_clause = " — " + phrases.get("delivering_specs", "delivering {specs}").format(specs=spec_str)

    breaking_suffix = ""
    if ver.breaking:
        breaking_suffix = " " + phrases.get("breaking_clause", "with breaking API/contract changes")
    elif ver.semantic_label == "feat":
        breaking_suffix = " " + phrases.get("compat_clause", "while maintaining backward compatibility")

    if eff_mode == "concise":
        tpl = phrases.get(
            "concise_template",
            "{stage_intro} v{short_version} {semantic_verb}{scope_clause}{spec_clause}{breaking_suffix}, "
            "sealed via Merkle proof {proof}.",
        )
        return tpl.format(
            stage_intro=stage_intro,
            short_version=ver.short_format(),
            semantic_verb=semantic_verb,
            scope_clause=scope_clause,
            spec_clause=spec_clause,
            breaking_suffix=breaking_suffix,
            proof=ver.ast_proof,
        ).strip()

    # Narrative mode: build provenance + governance sentences
    prov_parts: list[str] = []
    if ver.iss_citations:
        prov_parts.append(phrases.get(
            "ticket_clause",
            "under ticket {tickets}",
        ).format(tickets=join_natural(ver.iss_citations, and_word=and_word, max_inline=3)))
    if ver.tsk_citations:
        prov_parts.append(phrases.get(
            "branch_clause",
            "on branch {branches}",
        ).format(branches=join_natural(ver.tsk_citations, and_word=and_word, max_inline=2)))
    if ver.git_citations:
        prov_parts.append(phrases.get(
            "commit_clause",
            "(commit {commits})",
        ).format(commits=", ".join(ver.git_citations)))

    provenance_sentence = ""
    if prov_parts:
        provenance_sentence = f"{phrases.get('provenance_prefix', 'Developed')} {' '.join(prov_parts)}, "
        gov_head = "this build " if eff_lang == "en" else "build ini "
    else:
        gov_head = "This build " if eff_lang == "en" else "Build ini "

    gov_parts: list[str] = [
        phrases.get(
            "kernel_clause", "operating under Meta-Kernel v{k1} and Architectural Invariants v{k2}",
        ).format(
            k1=ver.k1_kernel, k2=ver.k2_invariant
        )
    ]
    if inv_labels:
        inv_str = join_natural(
            inv_labels,
            and_word=and_word,
            max_inline=max_inline,
            additional_singular=connectors.get("additional_invariant_singular", "1 additional invariant"),
            additional_plural=connectors.get("additional_invariant_plural", "{count} additional invariants"),
        )
        gov_parts.append(phrases.get(
            "enforcing_invariants",
            "while enforcing {invariants}",
        ).format(invariants=inv_str))
    if snap is not None and snap.evidence:
        gov_parts.append(phrases.get(
            "evidence_clause",
            "backed by {count} verified execution check(s)",
        ).format(count=len(snap.evidence)))
    gov_parts.append(phrases.get(
        "merkle_clause",
        "and cryptographically sealed via AST/Spec Merkle proof {proof}",
    ).format(proof=ver.ast_proof))

    governance_sentence = gov_head + ", ".join(gov_parts[:-1]) + " " + gov_parts[-1] + "."
    tpl = phrases.get(
        "narrative_template",
        "{stage_intro} v{short_version} {semantic_verb}{scope_clause}{spec_clause}{breaking_suffix}. "
        "{provenance_sentence}{governance_sentence}",
    )
    return tpl.format(
        stage_intro=stage_intro,
        short_version=ver.short_format(),
        semantic_verb=semantic_verb,
        scope_clause=scope_clause,
        spec_clause=spec_clause,
        breaking_suffix=breaking_suffix,
        provenance_sentence=provenance_sentence,
        governance_sentence=governance_sentence,
    ).strip()
