from __future__ import annotations

import argparse


def _common_parent() -> argparse.ArgumentParser:
    cp = argparse.ArgumentParser(add_help=False)
    cp.add_argument("--root", default=".", help="Project root directory (default: .)")
    cp.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    return cp
