"""Auto-generate CLI Reference Markdown pages directly from argparse parser."""

from __future__ import annotations

import argparse
from pathlib import Path

from didsemver.entrypoints.cli.app import _build_parser


def _frontmatter(title: str, desc: str) -> str:
    return (
        "---\n"
        f"title: {title}\n"
        f"description: {desc}\n"
        "status: stable\n"
        'owner: "@didsemver/docs-maintainers"\n'
        "last_reviewed: 2026-12-10\n"
        "tags: [reference, cli]\n"
        "hide:\n"
        "  - footer\n"
        "---\n\n"
    )


def main() -> None:
    parser = _build_parser()
    sub_action = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    out_dir = Path("docs/03-reference/cli")
    out_dir.mkdir(parents=True, exist_ok=True)

    groups = {
        "governance": ["init", "validate", "status", "compile", "promote", "demote", "diff", "blast-radius", "doctor", "export", "verify", "resolve", "learn", "index", "keys", "changelog", "docs"],
        "lifecycle": ["add-feature", "list-features", "deprecate-feature", "remove-feature", "add-rule", "add-adr", "add-prd", "add-rfc", "add-sop"],
        "adopt-swarm": ["adopt", "dispatch", "swarm", "hook", "lease", "watchdog", "memory", "telemetry"],
        "git-and-system": ["git", "plugin", "mcp", "tui"],
    }

    # Index page
    idx_lines = [
        _frontmatter("CLI Reference", "Complete auto-generated command reference for didsemver."),
        "# CLI Reference",
        "",
        "All commands support global flags `--root <path>` and `--json`.",
        "",
        "| Group | Commands |",
        "| :--- | :--- |",
    ]
    for grp, cmds in groups.items():
        idx_lines.append(f"| [{grp.title()}]({grp}.md) | " + ", ".join(f"`{c}`" for c in cmds) + " |")
    idx_lines.append("")
    (out_dir / "index.md").write_text("\n".join(idx_lines), encoding="utf-8")

    # Group pages
    for grp, cmds in groups.items():
        lines = [
            _frontmatter(f"CLI: {grp.title()}", f"Auto-generated CLI reference for {grp} commands."),
            f"# CLI Commands: {grp.title()}",
            "",
        ]
        for cmd in cmds:
            sp = sub_action.choices.get(cmd)
            if sp is None:
                continue
            lines.append(f"## `didsemver {cmd}`")
            lines.append("")
            if sp.description:
                lines.append(sp.description)
                lines.append("")
            lines.append("```text")
            lines.append(sp.format_help().strip())
            lines.append("```")
            lines.append("")
        (out_dir / f"{grp}.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"Generated CLI docs in {out_dir}")


if __name__ == "__main__":
    main()
