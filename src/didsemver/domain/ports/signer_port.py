from __future__ import annotations

from pathlib import Path
from typing import Protocol, Tuple, runtime_checkable


@runtime_checkable
class SignerPort(Protocol):
    """Cryptographic signing & verification boundary (Ed25519)."""

    def ensure_keys(self, project_root: Path) -> Tuple[Path, Path]: ...
    def sign_text(self, project_root: Path, text: str) -> Tuple[str, str]: ...
    def verify_text(self, project_root: Path, text: str, signature_b64: str) -> bool: ...
