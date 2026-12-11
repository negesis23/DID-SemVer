from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.lang_detector.is_binary_bytes import is_binary_bytes


def is_binary_file(path: Path, sniff_bytes: int = 4096) -> bool:
    try:
        with path.open("rb") as fh:
            return is_binary_bytes(fh.read(sniff_bytes))
    except OSError:
        return True
