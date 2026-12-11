from __future__ import annotations

import re

SECRET_SCRUB_RE = [
    re.compile(r"(AKIA[0-9A-Z]{16})"),
    re.compile(r"((?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,})"),
    re.compile(r"((?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,})"),
    re.compile(r"(Bearer\s+[A-Za-z0-9\-._~+/]+=*)"),
    re.compile(r"(Basic\s+[A-Za-z0-9+/=]{8,})"),
    re.compile(r"(-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----)"),
    re.compile(r"([a-zA-Z][a-zA-Z0-9+.-]*://[^\s:@/]+:[^\s@/]+@)"),
    re.compile(r"(xox[baprs]-[A-Za-z0-9-]{10,})"),
    re.compile(r"(AIza[0-9A-Za-z_-]{35})"),
    re.compile(
        r"(?i)((?:password|passwd|api_key|apikey|secret_key|access_token|private_key)"
        r"\s*[=:]\s*['\"]?[^\s'\"]{6,})"
    ),
]

_SAFE_SID_RE = re.compile(r"[^A-Za-z0-9_.-]+")
