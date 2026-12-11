from __future__ import annotations

from pathlib import Path


def _infer_domain(rel: str) -> str:
    parts = [p for p in Path(rel).parts if p not in (".", "")]
    if not parts:
        return "CORE"
    # Unwrap common source/test roots across any language/ecosystem
    unwrap = {
        "src", "app", "lib", "pkg", "internal", "cmd", "crates", "packages", "services", "modules", "tests",
        "test", "__tests__", "spec", "specs", "features",
    }
    if parts[0].lower() in unwrap and len(parts) > 1:
        cand = parts[1]
    else:
        cand = parts[0]
    stem = Path(cand).stem
    for prefix in ("test_", "spec_"):
        if stem.startswith(prefix):
            stem = stem[len(prefix):]
    for suffix in ("_test", ".test", ".spec", "_spec", "Test", "Tests", "Spec", "Specs"):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
    clean = "".join(ch if ch.isalnum() else "_" for ch in stem).strip("_").upper()
    return clean or "CORE"
