from __future__ import annotations

import os
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from didsemver.adapters.security.signing.key_dir import key_dir
from didsemver.adapters.security.signing.key_id_of import _key_id_of
from didsemver.adapters.security.signing.trust_dir import trust_dir


def generate_keypair(project_root: Path) -> str:
    priv = Ed25519PrivateKey.generate()
    kid = _key_id_of(priv.public_key())
    kd = key_dir()
    kd.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(kd, 0o700)
    except OSError:
        pass
    priv_path = kd / f"{kid}.pem"
    priv_path.write_bytes(priv.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    try:
        os.chmod(priv_path, 0o600)
    except OSError:
        pass
    td = trust_dir(project_root)
    td.mkdir(parents=True, exist_ok=True)
    (td / f"{kid}.pub").write_bytes(priv.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    return kid
