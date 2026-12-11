from __future__ import annotations

HOOK_PAYLOAD_SCHEMA = {
    "type": "object",
    "properties": {
        "tool_name": {"type": "string"},
        "tool_input": {"type": "object"},
        "file_path": {"type": "string"},
        "command": {"type": "string"},
        "message": {"type": "string"},
        "raw": {"type": "string"},
        "session_id": {"type": "string"},
    },
    "additionalProperties": True,
}

PROTECTED_GOV_PATHS = (
    ".agent-gov/MANIFEST.lock",
    ".agent-gov/LEDGER.jsonl",
    ".agent-gov/trust/",
    ".agent-gov/SUBAGENT_RECEIPTS/",
    ".agent-gov/.keys/",
    ".agent-gov/FILE_LEASES.json",
    ".agent-gov/WATCHDOG_STATE.json",
)

DANGEROUS_BASH_PATTERNS = [
    (
        (
            r"(?:^|[\s;|&/])rm\s+(?:-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r|"
            r"-r\s+-f|-f\s+-r|--recursive\s+--force|--force\s+--recursive)\b"
        ),
        "Destructive recursive force delete (`rm -rf`)",
    ),
    (r"\bgit\b.*\bpush\b.*(?:--force(?:-with-lease)?|\s-f\b)", "Force push (`git push --force` / `-f`)"),
    (
        r"\bgit\b.*(?:\bcommit\b.*(?:--no-verify|\s-n\b)|-c\s+core\.hooksPath=)",
        "Hook bypass (`git commit --no-verify` / `core.hooksPath`)",
    ),
    (
        (
            r"(?:\b(?:curl|wget)\b.*\|\s*(?:sh|bash|zsh|dash|python3?|node)|"
            r"\b(?:sh|bash|zsh|dash|python3?)\s+<\(\s*(?:curl|wget)\b)"
        ),
        "Unverified remote pipe/process execution",
    ),
    (
        (
            r"(?:MANIFEST\.lock|LEDGER\.jsonl|FILE_LEASES\.json|WATCHDOG_STATE\.json|"
            r"SUBAGENT_RECEIPTS|\.agent-gov/(?:trust|\.keys)|\.agent-gov/\*)"
        ),
        "Direct shell mutation of signed governance trust files",
    ),
]
