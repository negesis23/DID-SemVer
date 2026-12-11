from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from didsemver.entrypoints.mcp.server.handle_tool_call import _handle_tool_call
from didsemver.entrypoints.mcp.server.server_constants import TOOLS


def run_mcp_stdio(project_root: Path) -> None:
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        req_id = None
        try:
            req = json.loads(line)
            if not isinstance(req, dict):
                sys.stdout.write(json.dumps({
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32600, "message": "Invalid Request: expected JSON object"},
                }) + "\n")
                sys.stdout.flush()
                continue
            req_id, method, params = req.get("id"), req.get("method", ""), req.get("params") or {}
            res: dict[str, Any]
            if method == "initialize":
                res = {
                    "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                    "serverInfo": {"name": "didsemver-mcp", "version": "0.1.0"},
                }
            elif method == "notifications/initialized":
                continue
            elif method == "tools/list":
                res = {"tools": TOOLS}
            elif method == "tools/call":
                out = _handle_tool_call(params.get("name", ""), params.get("arguments") or {}, project_root)
                res = {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]}
            else:
                if req_id is not None:
                    sys.stdout.write(json.dumps({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32601, "message": f"Method not found: {method}"},
                    }) + "\n")
                    sys.stdout.flush()
                continue
            if req_id is not None:
                sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": req_id, "result": res}) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            if req_id is not None:
                sys.stdout.write(json.dumps({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32000, "message": str(exc)},
                }) + "\n")
                sys.stdout.flush()
