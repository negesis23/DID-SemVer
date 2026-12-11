"""Verify CLI Reference docs stay in sync with argparse (non-destructive by default)."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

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


def _check_sync(docs_dir: Path, cmds: list[str]) -> list[str]:
    if not docs_dir.is_dir():
        return [f"Missing directory: {docs_dir}"]
    combined = "\n".join(p.read_text(encoding="utf-8") for p in sorted(docs_dir.glob("*.md")))
    return [f"Undocumented CLI command: `didsemver {c}`" for c in cmds if f"didsemver {c}" not in combined]


def _write_drafts(out_dir: Path, sub_action: argparse._SubParsersAction) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    groups = {
        "governance": [
            "init", "validate", "status", "compile", "promote", "demote", "diff",
            "blast-radius", "doctor", "export", "verify", "resolve", "learn",
            "index", "keys", "changelog", "docs",
        ],
        "lifecycle": [
            "add-feature", "list-features", "deprecate-feature", "remove-feature",
            "add-rule", "add-adr", "add-prd", "add-rfc", "add-sop",
        ],
        "adopt-swarm": [
            "adopt", "dispatch", "swarm", "hook", "lease", "watchdog", "memory", "telemetry",
        ],
        "git-and-system": ["git", "plugin", "mcp", "tui"],
    }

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
            lines.extend([f"## `didsemver {cmd}`", ""])
            if sp.description:
                lines.extend([sp.description, ""])
            lines.extend(["```text", sp.format_help().strip(), "```", ""])
        (out_dir / f"{grp}.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify or draft CLI reference docs.")
    ap.add_argument(
        "--write-to",
        type=Path,
        default=None,
        help="Optional directory to write draft markdown files (never overwrites curated docs by default).",
    )
    args = ap.parse_args()

    parser = _build_parser()
    sub_action = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))

    if args.write_to is not None:
        _write_drafts(args.write_to, sub_action)
        print(f"Generated draft CLI docs in {args.write_to}")
        return 0

    docs_dir = Path("docs/03-reference/cli")
    missing = _check_sync(docs_dir, sorted(sub_action.choices.keys()))
    if missing:
        for item in missing:
            print(f"ERROR: {item}", file=sys.stderr)
        return 1
    print(f"Verified CLI docs sync in {docs_dir} ({len(sub_action.choices)} commands covered)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
