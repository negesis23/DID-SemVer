"""Verify Configuration & Profile Schema Reference stays in sync (non-destructive by default)."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from didsemver.adapters.config import GovConfig, load_profiles


def _check_sync(doc_path: Path, cfg_fields: list[str], profile_names: list[str]) -> list[str]:
    if not doc_path.is_file():
        return [f"Missing file: {doc_path}"]
    text = doc_path.read_text(encoding="utf-8")
    missing = [f"Undocumented GovConfig field: `{f}`" for f in cfg_fields if f"`{f}`" not in text]
    missing.extend(
        f"Undocumented profile: `{p}`" for p in profile_names if f"`{p}`" not in text
    )
    return missing


def _write_draft(out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    cfg = GovConfig()
    profiles = load_profiles()

    lines = [
        "---",
        "title: Configuration & Profiles",
        "description: Auto-generated schema for .agent-gov/config.yaml and governance profiles.",
        "status: stable",
        'owner: "@didsemver/core-engineers"',
        "last_reviewed: 2026-12-10",
        "tags: [reference, configuration, profiles]",
        "hide:",
        "  - footer",
        "---",
        "",
        "# Configuration & Governance Profiles",
        "",
        "## `.agent-gov/config.yaml` Schema",
        "",
        "| Field | Type | Default |",
        "| :--- | :--- | :--- |",
    ]
    for name, field in GovConfig.model_fields.items():
        val = getattr(cfg, name)
        lines.append(f"| `{name}` | `{field.annotation}` | `{val}` |")

    lines.extend([
        "",
        "## Built-in Governance Profiles",
        "",
        "| Profile | Contract File | Required Files | Extra Invariants |",
        "| :--- | :--- | :--- | :--- |",
    ])
    for pname, spec in sorted(profiles.items()):
        req = ", ".join(f"`{x}`" for x in spec.required_files) or "-"
        inv = ", ".join(f"`{x}`" for x in spec.extra_invariants) or "-"
        lines.append(f"| `{pname}` | `{spec.contract_file}` | {req} | {inv} |")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify or draft configuration schema docs.")
    ap.add_argument(
        "--write-to",
        type=Path,
        default=None,
        help="Optional file path to write draft markdown (never overwrites curated docs by default).",
    )
    args = ap.parse_args()

    if args.write_to is not None:
        _write_draft(args.write_to)
        print(f"Generated draft schema doc at {args.write_to}")
        return 0

    doc_path = Path("docs/03-reference/configuration.md")
    fields = list(GovConfig.model_fields.keys())
    profiles = sorted(load_profiles().keys())
    missing = _check_sync(doc_path, fields, profiles)
    if missing:
        for item in missing:
            print(f"ERROR: {item}", file=sys.stderr)
        return 1
    print(
        f"Verified schema docs sync in {doc_path} "
        f"({len(fields)} fields, {len(profiles)} profiles covered)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
