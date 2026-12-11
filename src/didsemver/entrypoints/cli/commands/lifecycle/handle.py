from __future__ import annotations

import argparse
from pathlib import Path

from didsemver.ui.renderers import emit_output


def handle(args: argparse.Namespace, root: Path, as_json: bool) -> int:
    from didsemver.application.generator import (
        add_adr,
        add_feature,
        add_prd,
        add_rfc,
        add_rule,
        add_sop,
        deprecate_feature,
        list_features,
        remove_feature,
    )

    if args.cmd == "add-feature":
        emit_output({"ok": True, "created": add_feature(root, args.name, force=args.force)}, True)
        return 0
    if args.cmd == "list-features":
        emit_output({"features": list_features(root)}, True)
        return 0
    if args.cmd == "deprecate-feature":
        emit_output(deprecate_feature(root, args.name), True)
        return 0
    if args.cmd == "remove-feature":
        res = remove_feature(root, args.name, archive=not args.purge, force=args.force)
        emit_output(res, True)
        return 0 if res.get("ok") else 1
    if args.cmd == "add-rule":
        emit_output(
            add_rule(
                root,
                args.feature,
                args.id,
                args.title,
                target=args.target,
                files=args.files,
                tests=args.tests,
                symbols=args.symbols,
                verify_cmd=args.verify_cmd,
                potential_risk=args.risk or None,
            ),
            True,
        )
        return 0
    if args.cmd == "add-adr":
        emit_output(
            add_adr(
                root,
                args.title,
                context=args.context,
                decision=args.decision,
                consequences=args.consequences,
                depends=args.depends,
            ),
            True,
        )
        return 0
    if args.cmd == "add-prd":
        emit_output(
            add_prd(
                root,
                args.title,
                problem=args.problem,
                users=args.users,
                metrics=args.metrics,
                feature_name=args.feature,
            ),
            True,
        )
        return 0
    if args.cmd == "add-rfc":
        emit_output(
            add_rfc(
                root,
                args.title,
                summary=args.summary,
                motivation=args.motivation,
                proposal=args.proposal,
                status=args.status,
            ),
            True,
        )
        return 0
    if args.cmd == "add-sop":
        emit_output(
            add_sop(root, args.title, trigger=args.trigger, steps=args.steps, rollback=args.rollback), True,
        )
        return 0
    return 1
