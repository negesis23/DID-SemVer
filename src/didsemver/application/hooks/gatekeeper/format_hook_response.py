from __future__ import annotations

import json


def format_hook_response(cli: str, hook_name: str, allowed: bool, reason: str) -> str:
    lower_hook = hook_name.lower()
    if "sessionstart" in lower_hook:
        if cli in ("claude", "codex"):
            return json.dumps({
                "hookSpecificOutput": {
                    "hookEventName": hook_name,
                    "additionalContext": reason,
                }
            })
        return json.dumps({"status": "allow", "hook": hook_name, "additionalContext": reason})

    if cli == "claude":
        return json.dumps({
            "hookSpecificOutput": {
                "hookEventName": hook_name,
                "permissionDecision": "allow" if allowed else "deny",
                "permissionDecisionReason": reason,
            }
        })

    if cli == "codex":
        if "pretooluse" in lower_hook:
            if allowed:
                return json.dumps({})
            return json.dumps({
                "hookSpecificOutput": {
                    "hookEventName": hook_name,
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            })
        if allowed:
            return json.dumps({})
        return json.dumps({"decision": "block", "reason": reason})

    if cli == "cursor":
        return json.dumps({
            "permission": "allow" if allowed else "deny",
            "user_message": reason,
            "agent_message": reason,
        })

    if cli == "antigravity":
        return json.dumps({"status": "allow" if allowed else "block", "hook": hook_name, "reason": reason})

    return json.dumps({"decision": "allow" if allowed else "deny", "reason": reason})
