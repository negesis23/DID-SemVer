from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.git.ops import _run_git, ensure_git_repo
from didsemver.resources.template_renderer import render_template


def generate_commit_template(project_root: Path) -> str:
    ensure_git_repo(project_root)
    cfg = load_config(project_root)
    snap = scan_governance(project_root)
    tpl = render_template(
        "git/gitmessage.txt.j2",
        max_chars=cfg.git.commit_header_max_chars,
        short_version=snap.version.short_format(),
        full_vector=snap.version.format(),
        merkle_root=snap.merkle_root,
    )
    p = project_root / ".gitmessage"
    p.write_text(tpl, encoding="utf-8")
    _run_git(project_root, ["config", "commit.template", ".gitmessage"])
    return str(p)
