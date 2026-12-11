from __future__ import annotations

import base64
from pathlib import Path
from typing import Optional, Tuple

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from didsemver.adapters.security.signing.ensure_keys import ensure_keys
from didsemver.adapters.security.signing.key_dir import key_dir
from didsemver.adapters.security.signing.validate_key_id import _validate_key_id
from didsemver.domain.errors import SigningError


def sign_text(project_root: Path, payload: str, key_id: Optional[str] = None) -> Tuple[str, str]:
    kid = _validate_key_id(key_id) if key_id else ensure_keys(project_root)
    priv_path = key_dir() / f"{kid}.pem"
    if not priv_path.is_file():
        raise SigningError(f"Private key {kid} not found in {key_dir()}")
    key = serialization.load_pem_private_key(priv_path.read_bytes(), password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise SigningError(f"Key {kid} is not Ed25519")
    sig = key.sign(payload.encode("utf-8"))
    return kid, base64.b64encode(sig).decode("ascii")
