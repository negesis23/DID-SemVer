from __future__ import annotations

import contextlib
import sys
from typing import Any

termios: Any
try:
    import termios
except ImportError:
    termios = None


@contextlib.contextmanager
def _tty_guard():
    saved = None
    fd = None
    if termios is not None:
        try:
            if sys.stdin.isatty():
                fd = sys.stdin.fileno()
                saved = termios.tcgetattr(fd)
        except Exception:
            saved = None
            fd = None
    try:
        yield
    finally:
        if termios is not None and saved is not None and fd is not None:
            try:
                termios.tcsetattr(fd, termios.TCSADRAIN, saved)
                termios.tcflush(fd, termios.TCIFLUSH)
            except Exception:
                pass
            try:
                sys.stderr.write("\x1b[0m\x1b[?25h")
                sys.stderr.flush()
            except Exception:
                pass
