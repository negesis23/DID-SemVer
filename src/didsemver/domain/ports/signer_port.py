from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable


@runtime_checkable
class SignerPort(Protocol):
    """Cryptographic signing & verification boundary (Ed25519)."""

    def ensure_keys(self, project_root: Path) -> tuple[Path, Path]: ...
    def sign_text(self, project_root: Path, text: str) -> tuple[str, str]: ...
    def verify_text(self, project_root: Path, text: str, signature_b64: str) -> bool: ...
