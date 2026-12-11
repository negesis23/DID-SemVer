from __future__ import annotations

import base64
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from didsemver.adapters.security.signing.key_id_of import _key_id_of
from didsemver.adapters.security.signing.trust_dir import trust_dir
from didsemver.adapters.security.signing.validate_key_id import _validate_key_id
from didsemver.domain.errors import SigningError


def verify_text(project_root: Path, payload: str, key_id: str, signature_b64: str) -> bool:
    try:
        _validate_key_id(key_id)
        td = trust_dir(project_root).resolve()
        pub_path = (td / f"{key_id}.pub").resolve()
        if td not in pub_path.parents or pub_path.is_symlink() or not pub_path.is_file():
            return False
        pub = serialization.load_pem_public_key(pub_path.read_bytes())
        if not isinstance(pub, Ed25519PublicKey):
            return False
        if _key_id_of(pub) != key_id:
            return False
        pub.verify(base64.b64decode(signature_b64, validate=True), payload.encode("utf-8"))
        return True
    except (InvalidSignature, SigningError, ValueError):
        return False
