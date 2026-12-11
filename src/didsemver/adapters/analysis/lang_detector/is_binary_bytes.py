from __future__ import annotations


def is_binary_bytes(sample: bytes) -> bool:
    if not sample:
        return False
    if b"\x00" in sample:
        return True
    # Count non-printable control bytes (excluding tab, LF, CR, FF)
    ctrl = sum(1 for b in sample if b < 32 and b not in (9, 10, 12, 13))
    return (ctrl / len(sample)) > 0.25
