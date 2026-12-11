from __future__ import annotations

import re
import threading

ALLOWED_RUNNERS = {"claude", "agy", "codex", "cursor-agent"}

_WORKTREE_LOCK = threading.Lock()

_ANSI_OSC_RE = re.compile(r"\x1b(?:\][^\x07\x1b]*(?:\x07|\x1b\\)|\[[0-9;<=>?]*[ -/]*[@-~]|[@-Z\\-_])")

_VERDICT_BLOCKED_RE = re.compile(
    (
        r"(?im)(?:^|\b)(?:verdict|status)\s*(?:\*{1,2}\s*)?[:\-]\s*"
        r"(?:\*{1,2}\s*)*(?:blocked|failed|rejected|not\s+implemented)\b"
    )
)
