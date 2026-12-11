from __future__ import annotations

import signal
import sys


def _install_signal_handlers() -> None:
    def _on_sig(signum: int, _frame: object) -> None:
        sys.stderr.write(f"\nInterrupted by signal {signum}.\n")
        raise SystemExit(130)

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _on_sig)
        except (ValueError, OSError):
            pass
