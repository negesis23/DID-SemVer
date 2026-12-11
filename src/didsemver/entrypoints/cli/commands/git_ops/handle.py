from __future__ import annotations

import argparse
from pathlib import Path

from didsemver.ui.renderers import emit_output


def handle(args: argparse.Namespace, root: Path, as_json: bool) -> int:
    from didsemver.adapters.git.hooks import install_all_git_hooks
    from didsemver.adapters.git.ops import (
        git_branch,
        git_commit_governed,
        git_conflict_detect_and_resolve,
        git_log_governed,
        git_merge_governed,
        git_status,
        git_tag_semver,
        git_worktree,
    )
    from didsemver.adapters.git.release import (
        execute_governed_release,
        generate_commit_template,
        generate_pr_and_release_templates,
        generate_release_notes,
    )

    res = {
        "status": lambda: git_status(root),
        "branch": lambda: git_branch(root, args.action, args.name, force=args.force),
        "worktree": lambda: git_worktree(root, args.action, args.path, args.name),
        "commit": lambda: git_commit_governed(root, args.message, dry_run=args.dry_run, sign=args.sign),
        "tag": lambda: git_tag_semver(root, dry_run=args.dry_run, sign=args.sign, force=args.force),
        "merge": lambda: git_merge_governed(root, args.name or "", args.strategy),
        "conflict": lambda: git_conflict_detect_and_resolve(root, args.strategy, args.path),
        "log": lambda: git_log_governed(root),
        "hooks": lambda: {"ok": True, "installed_hooks": install_all_git_hooks(root)},
        "commit-template": lambda: {"ok": True, "commit_template": generate_commit_template(root)},
        "pr-template": lambda: {"ok": True, "templates": generate_pr_and_release_templates(root)},
        "release-notes": lambda: {
            "ok": True,
            "release_notes": (generate_release_notes(root, True), str(root / "RELEASE_NOTES.md"))[1],
        },
        "release": lambda: execute_governed_release(root, args.stage, dry_run=args.dry_run),
    }[args.git_cmd]()
    emit_output(res, True)
    if isinstance(res, dict) and res.get("ok") is False:
        return 1
    return 0
