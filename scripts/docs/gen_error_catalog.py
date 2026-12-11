"""Auto-generate Exit Codes & Gatekeeper Violation Catalog from domain/errors.py and gates.py."""

from __future__ import annotations

import inspect
import re
from pathlib import Path

from didsemver.domain import errors, gates


def main() -> None:
    out = Path("docs/03-reference/exit-codes.md")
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
        "| `2` | Hook Gatekeeper active block (anti-tamper, lease conflict, secret leak, invalid Conventional Commit) |",
        "| `130` | Interrupted by `SIGINT` / `SIGTERM` |",
        "",
        "## Domain Exceptions (`didsemver.domain.errors`)",
        "",
        "| Exception | Description |",
        "| :--- | :--- |",
    ]
    for name, obj in inspect.getmembers(errors, inspect.isclass):
        if obj.__module__ == errors.__name__:
            doc = (inspect.getdoc(obj) or "-").splitlines()[0]
            lines.append(f"| `{name}` | {doc} |")

    gates_src = Path(gates.__file__).read_text(encoding="utf-8")
    codes = sorted(set(re.findall(r'_v\("([A-Z0-9_]+)"', gates_src)))
    lines.extend(["", "## Gatekeeper Violation Codes", "", "| Violation Code |", "| :--- |"])
    for c in codes:
        lines.append(f"| `{c}` |")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out}")


if __name__ == "__main__":
    main()
