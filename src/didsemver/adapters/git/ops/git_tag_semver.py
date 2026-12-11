from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.run_git import _run_git


def git_tag_semver(
    project_root: Path,
    dry_run: bool = False,
    sign: bool = False,
    force: bool = False,
    moving_minor: bool = False,
) -> dict[str, Any]:
    ensure_git_repo(project_root)
    snap = scan_governance(project_root)
    v = snap.version
    short_v = v.short_format()
    tag = f"v{short_v}"
    minor_tag = f"v{v.k3_major}.{v.k3_minor}"
    if dry_run:
        return {
            "ok": True, "dry_run": True, "tag": tag, "minor_tag": minor_tag if moving_minor else None,
            "short_version": short_v, "vector": v.format(),
        }

    flag = "-s" if sign else "-a"
    args = ["tag", flag, tag, "-m", f"DID-SemVer-Short: {short_v}\nDID-SemVer-Vector: {v.format()}"]
    if force:
        args.insert(1, "-f")
    rc, out, err = _run_git(project_root, args)
    created_tags = [tag] if rc == 0 else []
    if rc == 0 and moving_minor:
        rc2, _, _ = _run_git(project_root, ["tag", "-f", flag, minor_tag, "-m", f"Moving minor tag -> {tag}"])
        if rc2 == 0:
            created_tags.append(minor_tag)
    return {
        "ok": rc == 0, "tag": tag, "tags": created_tags, "short_version": short_v, "vector": v.format(),
        "output": out or err,
    }
