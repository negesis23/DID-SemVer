from __future__ import annotations

from pathlib import Path
from typing import List

from didsemver.adapters.git.ops import ensure_git_repo
from didsemver.adapters.plugins.agent_catalog import resolve_cli_invocation
from didsemver.resources.template_renderer import render_template


def install_all_git_hooks(project_root: Path) -> List[str]:
    ensure_git_repo(project_root)
    hooks_dir = project_root / ".git" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    _, _, _, cli_str = resolve_cli_invocation()
    hook_templates = {
        "pre-commit": "git/pre_commit.sh.j2",
        "prepare-commit-msg": "git/prepare_commit_msg.sh.j2",
        "commit-msg": "git/commit_msg.sh.j2",
        "post-merge": "git/post_merge.sh.j2",
        "pre-push": "git/pre_push.sh.j2",
    }
    created: List[str] = []
    for name, tpl in hook_templates.items():
        hp = hooks_dir / name
        hp.write_text(render_template(tpl, cli_str=cli_str), encoding="utf-8")
        hp.chmod(0o755)
        created.append(str(hp))
    return created
