from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.domain.models import GovernanceSnapshot


def write_agent_card(project_root: Path, snap: Optional[GovernanceSnapshot] = None) -> Path:
    """Generate .well-known/agent.json discovery manifest with version, MCP tools, and Ed25519 fingerprint."""
    s = snap or scan_governance(project_root)
    trust_pubs = sorted((project_root / ".agent-gov" / "trust").glob("*.pub")) if (project_root / ".agent-gov" / "trust").is_dir() else []
    pub_fp = trust_pubs[0].stem if trust_pubs else ""
    from didsemver.entrypoints.mcp.server import TOOLS

    card = {
        "schema": "https://didsemver.dev/schemas/agent-card/v1",
        "name": project_root.name or "didsemver-project",
        "short_version": s.version.short_format(),
        "gov_digest": s.version.gov_digest(),
        "vector_version": s.version.format(),
        "profile": s.profile,
        "stage": s.version.stage.value,
        "merkle_root": s.merkle_root,
        "ed25519_public_key_sha256": pub_fp,
        "capabilities": {
            "mcp": True,
            "hooks": True,
            "isolated_subagents": True,
            "file_leases": True,
        },
        "mcp_tools": [t["name"] for t in TOOLS],
        "llms_txt": "./llms.txt",
        "llms_full_txt": "./llms-full.txt",
    }
    out = project_root / ".well-known" / "agent.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
    return out
