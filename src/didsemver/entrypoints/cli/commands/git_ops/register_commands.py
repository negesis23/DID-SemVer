from __future__ import annotations

import argparse


def register_commands(sub: argparse._SubParsersAction, common: argparse.ArgumentParser) -> None:
    s_git = sub.add_parser("git", help="Sovereign Git & Conventional Release control plane", parents=[common])
    s_git.add_argument(
        "git_cmd",
        choices=[
            "status", "branch", "worktree", "commit", "tag", "merge", "conflict", "log", "hooks",
            "commit-template", "pr-template", "release-notes", "release",
        ],
        help="Git subcommand",
    )
    s_git.add_argument("--action", default="list", help="Action for branch/worktree")
    s_git.add_argument("--name", default=None, help="Branch name")
    s_git.add_argument("--path", default=None, help="Worktree or conflict file path")
    s_git.add_argument(
        "--message", default=None,
        help="Conventional Commit message (omit or pass 'auto' to synthesize from staged files & specs)",
    )
    s_git.add_argument("--strategy", default="invariant-wins", help="Conflict resolution strategy")
    s_git.add_argument("--stage", default=None, help="Target stage for governed release")
    s_git.add_argument(
        "--dry-run", action="store_true", help="Preview commit/tag/release without mutating git",
    )
    s_git.add_argument("--sign", action="store_true", help="GPG/SSH sign commit or tag (-S / -s)")
    s_git.add_argument("--force", action="store_true", help="Force branch delete or tag overwrite")
