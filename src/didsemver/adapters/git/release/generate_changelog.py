from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.git.ops import git_log_governed
from didsemver.adapters.git.release.last_tag import _last_tag
from didsemver.adapters.telemetry.ledger import record_telemetry
from didsemver.application.swarm.orchestrator import list_receipts
from didsemver.domain.conventional import parse_conventional_commit
from didsemver.domain.models import Category
from didsemver.domain.narrator import narrate_version
from didsemver.resources.template_renderer import render_template


def _fallback_feature_entries(snap) -> list[str]:
    entries: list[str] = []
    covered_features = set()
    for r in snap.rules.values():
        if r.category == Category.K3_DOMAIN:
            feat = r.feature or r.module
            covered_features.add(feat)
            constraint = f" — {r.spec.constraint}" if r.spec.constraint else ""
            entries.append(f"- `{feat}` (`{r.rule_id}`): {r.title}{constraint}")
    for feat in snap.features:
        if feat not in covered_features:
            entries.append(f"- Feature topology `{feat}`")
    return entries


def generate_changelog(project_root: Path, write_file: bool = True) -> str:
    cfg = load_config(project_root)
    snap = scan_governance(project_root)
    prev_tag = _last_tag(project_root)
    commits = git_log_governed(project_root, limit=cfg.git.changelog_max_commits, since_tag=prev_tag)
    if not commits and prev_tag:
        commits = git_log_governed(project_root, limit=cfg.git.changelog_max_releases)
    receipts = list_receipts(project_root)
    now = datetime.now(UTC).strftime("%Y-%m-%d")
    short_v, full_v, digest = snap.version.short_format(), snap.version.format(), snap.version.gov_digest()
    human_narrative = narrate_version(snap.version, snap=snap, project_root=project_root, mode="narrative")

    breaking, added, fixed, security, changed = [], [], [], [], []
    for c in commits:
        raw_msg = f"{c['subject']}\n{c.get('body', '')}".strip()
        cc = parse_conventional_commit(raw_msg, project_root=project_root)
        scope_lbl = f"{cc.scope}: " if cc.scope else ""
        desc = cc.description or c['subject']
        line = f"- `{c['hash']}` ({c['date']}) **{scope_lbl}**{desc}"
        if cc.valid and cc.breaking:
            breaking.append(line)
        elif cc.valid and cc.type == "feat":
            added.append(line)
        elif cc.valid and cc.type == "fix":
            fixed.append(line)
        elif cc.valid and cc.type == "sec":
            security.append(line)
        else:
            changed.append(line)

    added_items = added or _fallback_feature_entries(snap)
    security_items = security or (
        [
            f"- `{c}`: {snap.rules[c].title if c in snap.rules else 'Invariant'}"
            for c in snap.version.k2_citations
        ]
        if snap.version.k2_citations
        else []
    )
    new_section = render_template(
        "git/CHANGELOG_ENTRY.md.j2",
        short_version=short_v,
        date=now,
        full_vector=full_v,
        digest=digest,
        human_narrative=human_narrative,
        breaking=breaking,
        added=added_items,
        fixed=fixed,
        security=security_items,
        changed=changed,
        receipts=receipts,
    ).rstrip() + "\n"

    header = render_template("git/CHANGELOG_HEADER.md.j2")
    cl_path = project_root / "CHANGELOG.md"
    if cl_path.is_file():
        existing = cl_path.read_text(encoding="utf-8")
        marker = f"## [{short_v}]"
        idx = existing.find("\n## [")
        if idx != -1:
            body_old = existing[idx + 1:]
            if body_old.startswith(marker):
                next_idx = body_old.find("\n## [", len(marker))
                body_old = body_old[next_idx + 1:] if next_idx != -1 else ""
            content = header + "\n" + new_section + ("\n" + body_old.lstrip() if body_old.strip() else "")
        else:
            content = header + "\n" + new_section
    else:
        content = header + "\n" + new_section

    if write_file:
        cl_path.write_text(content, encoding="utf-8")
    record_telemetry(
        project_root, "CHANGELOG_GEN", "didsemver-changelog-scribe",
        {"version": short_v, "commits": len(commits)}, semver=full_v,
    )
    return content
