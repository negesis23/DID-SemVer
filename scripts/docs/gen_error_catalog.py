"""Verify Exit Codes & Gatekeeper Violation Catalog stays in sync (non-destructive by default)."""

from __future__ import annotations

import argparse
import inspect
from pathlib import Path
import re
import sys

from didsemver.domain import errors, gates, parser


def _collect_error_classes() -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for name, obj in inspect.getmembers(errors, inspect.isclass):
        if issubclass(obj, Exception):
            doc = (inspect.getdoc(obj) or "-").splitlines()[0]
            out.append((name, doc))
    return sorted(out)


def _collect_violation_codes() -> list[str]:
    codes: set[str] = set()
    for pkg in (gates, parser):
        pkg_dir = Path(pkg.__file__).parent
        for py_file in pkg_dir.rglob("*.py"):
            src = py_file.read_text(encoding="utf-8")
            codes.update(re.findall(r'_v\(\s*"([A-Z0-9_]+)"', src))
            codes.update(re.findall(r'Violation\(\s*(?:[^)]*?)code="([A-Z0-9_]+)"', src))
    return sorted(codes)


def _check_sync(doc_path: Path, err_names: list[str], codes: list[str]) -> list[str]:
    if not doc_path.is_file():
        return [f"Missing file: {doc_path}"]
    text = doc_path.read_text(encoding="utf-8")
    missing = [f"Undocumented error class: `{n}`" for n in err_names if f"`{n}`" not in text]
    missing.extend(f"Undocumented violation code: `{c}`" for c in codes if f"`{c}`" not in text)
    return missing


def _write_draft(out: Path, err_classes: list[tuple[str, str]], codes: list[str]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "---",
        "title: Exit Codes & Gatekeeper Catalog",
        "description: Auto-generated POSIX exit codes, exception hierarchy, and gatekeeper violation codes.",
        "status: stable",
        'owner: "@didsemver/core-engineers"',
        "last_reviewed: 2026-12-10",
        "tags: [reference, errors, gates]",
        "hide:",
        "  - footer",
        "---",
        "",
        "# Exit Codes & Gatekeeper Violation Catalog",
        "",
        "## POSIX Exit Codes",
        "",
        "| Exit Code | Meaning |",
        "| :--- | :--- |",
        "| `0` | Success / Gatekeeper passed |",
        "| `1` | General runtime or strict gatekeeper failure |",
        (
            "| `2` | Hook Gatekeeper active block "
            "(anti-tamper, lease conflict, secret leak, invalid Conventional Commit) |"
        ),
        "| `130` | Interrupted by `SIGINT` / `SIGTERM` |",
        "",
        "## Domain Exceptions (`didsemver.domain.errors`)",
        "",
        "| Exception | Description |",
        "| :--- | :--- |",
    ]
    for name, doc in err_classes:
        lines.append(f"| `{name}` | {doc} |")

    lines.extend(["", "## Gatekeeper Violation Codes", "", "| Violation Code |", "| :--- |"])
    for code in codes:
        lines.append(f"| `{code}` |")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify or draft exit codes and violation catalog.")
    ap.add_argument(
        "--write-to",
        type=Path,
        default=None,
        help="Optional file path to write draft markdown (never overwrites curated docs by default).",
    )
    args = ap.parse_args()

    err_classes = _collect_error_classes()
    codes = _collect_violation_codes()

    if args.write_to is not None:
        _write_draft(args.write_to, err_classes, codes)
        print(f"Generated draft error catalog at {args.write_to}")
        return 0

    doc_path = Path("docs/03-reference/exit-codes.md")
    missing = _check_sync(doc_path, [n for n, _ in err_classes], codes)
    if missing:
        for item in missing:
            print(f"ERROR: {item}", file=sys.stderr)
        return 1
    print(
        f"Verified error catalog sync in {doc_path} "
        f"({len(err_classes)} exceptions, {len(codes)} violation codes covered)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
