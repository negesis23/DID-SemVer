from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from didsemver.ui.renderers import emit_output, emit_panel


def handle(args: argparse.Namespace, root: Path, as_json: bool) -> int:
    if args.cmd == "adopt":
        from didsemver.application.adopter import adopt_project

        res = adopt_project(
            root,
            profile=args.profile,
            dry_run=args.dry_run,
            use_subagents=args.agents,
            runner_cmd=args.runner,
            use_worktree=args.worktree,
        )
        if as_json or args.dry_run:
            emit_output(res, True)
        else:
            emit_panel(
                "Brownfield Adoption",
                f"[bold green]Brownfield Adoption Complete[/]\n"
                f"Profile: [cyan]{res['profile']}[/] | Short: "
                f"[yellow]v{res['short_version']}[/] ([magenta]{res['gov_digest']}[/])\n"
                f"Features: {len(res['adopted_features'])} | Legacy Debt Quarantined: "
                f"{res['legacy_debt_count']} | Receipts: {res['receipts_count']}",
            )
        return 0 if res.get("ok") else 1

    if args.cmd == "dispatch":
        from didsemver.application.swarm.orchestrator import dispatch_all_features, run_isolated_subagent

        recs = dispatch_all_features(
            root, role=args.role, runner_cmd=args.runner,
        ) if args.all or not args.feature else [run_isolated_subagent(
            root,
            args.feature,
            role=args.role,
            runner_cmd=args.runner,
        )]
        if as_json:
            emit_output({"receipts": [r.model_dump() for r in recs]}, True)
        else:
            for r in recs:
                print(f"[{r.status}] {r.subagent_id} ({r.feature}/{r.role}) -> {r.output_summary}")
        return 0 if all(r.status == "COMPLETED" for r in recs) else 1

    if args.cmd == "swarm":
        from didsemver.application.swarm.orchestrator import run_consensus_swarm

        res = run_consensus_swarm(root, use_worktree=args.worktree, runner_cmd=args.runner)
        if as_json:
            emit_output(res, True)
        else:
            print(
                f"Consensus Swarm -> Passed: {res['passed_features']} | "
                f"Blocked: {res['blocked_features']} | Receipts: {res['receipts_count']}"
            )
        return 0 if not res["blocked_features"] else 1

    if args.cmd == "hook":
        from didsemver.application.hooks.gatekeeper import evaluate_hook_gate, format_hook_response

        raw_in = sys.stdin.read().strip() if not sys.stdin.isatty() else "{}"
        try:
            payload = json.loads(raw_in or "{}")
            if not isinstance(payload, dict):
                payload = {"raw": str(payload)}
        except json.JSONDecodeError:
            payload = {"message": raw_in, "raw": raw_in}
        ok, reason = evaluate_hook_gate(root, args.hook_name, payload)
        print(format_hook_response(args.cli, args.hook_name, ok, reason))
        if not ok:
            print(reason, file=sys.stderr)
            return 2
        return 0

    if args.cmd == "lease":
        from didsemver.application.swarm.leases import acquire_lease, release_lease, sweep_and_list_leases

        if args.action in ("acquire", "release") and not args.file:
            emit_output({"ok": False, "error": f"`--file` is required for `lease {args.action}`"}, True)
            return 1
        if args.action == "acquire":
            ok, msg = acquire_lease(root, args.file, args.session, ttl_s=args.ttl)
            emit_output({"ok": ok, "message": msg}, True)
            return 0 if ok else 1
        if args.action == "release":
            ok = release_lease(root, args.file, args.session)
            emit_output({"ok": ok, "released": ok}, True)
            return 0 if ok else 1
        emit_output({"leases": sweep_and_list_leases(root)}, True)
        return 0

    if args.cmd == "watchdog":
        from didsemver.application.swarm.watchdog import read_watchdog_state, reset_watchdog

        if args.action == "status":
            emit_output({"circuits": read_watchdog_state(root)}, True)
            return 0
        n = reset_watchdog(root, feature=args.feature)
        emit_output({"ok": True, "cleared": n}, True)
        return 0

    if args.cmd == "memory":
        from didsemver.adapters.telemetry.ledger import list_memories
        emit_output(list_memories(root, limit=args.limit), True)
        return 0

    if args.cmd == "telemetry":
        from didsemver.adapters.telemetry.ledger import tail_telemetry
        emit_output({"events": tail_telemetry(root, limit=args.limit)}, True)
        return 0

    return 1
