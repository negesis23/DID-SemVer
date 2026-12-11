from __future__ import annotations

import re
import threading

_CONSOLE_LOCK = threading.Lock()

_ANSI_OSC_RE = re.compile(r"\x1b(?:\][^\x07\x1b]*(?:\x07|\x1b\\)|\[[0-9;<=>?]*[ -/]*[@-~]|[@-Z\\-_])")
