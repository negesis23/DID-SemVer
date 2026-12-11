from __future__ import annotations

from pathlib import Path

from didsemver.adapters.security.signing.generate_keypair import generate_keypair
from didsemver.adapters.security.signing.key_dir import key_dir
from didsemver.adapters.security.signing.trusted_key_ids import trusted_key_ids


def ensure_keys(project_root: Path) -> str:
    kd = key_dir()
    for kid in trusted_key_ids(project_root):
        if (kd / f"{kid}.pem").is_file():
            return kid
    return generate_keypair(project_root)
