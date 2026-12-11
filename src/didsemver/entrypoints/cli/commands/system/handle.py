from __future__ import annotations

import argparse
from pathlib import Path

from didsemver.ui.renderers import emit_output


def handle(args: argparse.Namespace, root: Path, as_json: bool) -> int:
    if args.cmd == "plugin":
        from didsemver.adapters.plugins.ecosystem import install_plugin_ecosystem

        files = install_plugin_ecosystem(root, target=args.target)
        emit_output({"ok": True, "target": args.target, "installed_files": files}, True)
        return 0

    if args.cmd == "tui":
        from didsemver.entrypoints.tui.canvas_tui import DidSemVerCanvasTUI

        app = DidSemVerCanvasTUI(root)
        app.tab = args.tab
        app.run()
        return 0

    if args.cmd == "mcp":
        from didsemver.entrypoints.mcp.server import run_mcp_stdio

        run_mcp_stdio(root)
        return 0

    return 1
