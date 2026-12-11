"""Auto-generate Configuration & Profile Schema Reference from GovConfig and profiles.yaml."""

from __future__ import annotations

from pathlib import Path

from didsemver.adapters.config import GovConfig, load_profiles


def main() -> None:
    out = Path("docs/03-reference/configuration.md")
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

    lines.extend(["", "## Built-in Governance Profiles", "", "| Profile | Contract File | Required Files | Extra Invariants |", "| :--- | :--- | :--- | :--- |"])
    for pname, spec in sorted(profiles.items()):
        req = ", ".join(f"`{x}`" for x in spec.required_files) or "-"
        inv = ", ".join(f"`{x}`" for x in spec.extra_invariants) or "-"
        lines.append(f"| `{pname}` | `{spec.contract_file}` | {req} | {inv} |")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out}")


if __name__ == "__main__":
    main()
