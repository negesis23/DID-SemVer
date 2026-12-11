from __future__ import annotations

import argparse
import json
from pathlib import Path

from didsemver.ui.renderers import emit_output, emit_panel


def handle(args: argparse.Namespace, root: Path, as_json: bool) -> int:
    if args.cmd == "init":
        from didsemver.application.generator import scaffold_governance
        from didsemver.application.learner import write_lean_index
        from didsemver.domain.compiler import compile_and_bump

        files = scaffold_governance(root, profile=args.profile, force=args.force)
        write_lean_index(root)
        snap = compile_and_bump(root)
        raw = {
            "ok": True, "profile": args.profile, "short_version": snap.version.short_format(),
            "gov_digest": snap.version.gov_digest(), "files": files,
        }
        emit_panel(
            "DID-SemVer",
            (
                f"[bold green]DID-SemVer Initialized[/]\n"
                f"Profile: [cyan]{args.profile}[/] | Short: [yellow]v{snap.version.short_format()}[/] "
                f"([magenta]{snap.version.gov_digest()}[/])\nFiles: {len(files)}"
            ),
            as_json=as_json,
            raw_data=raw,
        )
        return 0

    if args.cmd in ("validate", "status"):
        from didsemver.domain.compiler import validate_governance
        from didsemver.domain.models import Stage

        st = Stage.from_code(args.stage) if args.stage else None
        snap = validate_governance(root, target_stage=st)
        res = {
            "ok": snap.gatekeeper_passed, "gatekeeper_passed": snap.gatekeeper_passed, "readonly": True,
            "short_version": snap.version.short_format(), "gov_digest": snap.version.gov_digest(),
            "stage": snap.version.stage.code, "reason": snap.gatekeeper_reason,
            "violations": [v.model_dump() for v in snap.violations],
        }
        if as_json:
            emit_output(res, True)
        else:
            from didsemver.domain.compiler import get_remediation
            st_lbl = "[green]PASSED[/]" if snap.gatekeeper_passed else "[red]BLOCKED[/]"
            body = (
                f"[bold]Status (read-only)[/]: {st_lbl}\n"
                f"Short: [yellow]v{snap.version.short_format()}[/] "
                f"([magenta]{snap.version.gov_digest()}[/]) | "
                f"Rules: {len(snap.rules)} | Violations: {len(snap.violations)}"
            )
            if snap.violations:
                hints = "\n".join(
                    f"• [red]{v.code}[/] ({v.rule_id or 'GLOBAL'}): {v.message}\n"
                    f"  [cyan]Fix:[/] {get_remediation(v.code, v.rule_id)}"
                    for v in snap.violations[:3]
                )
                body = f"{body}\n\n{hints}"
            emit_panel("Governance Status", body)
        return 0 if (not args.strict or snap.gatekeeper_passed) else 1

    if args.cmd == "compile":
        from didsemver.domain.compiler import compile_and_bump
        from didsemver.domain.models import Stage

        st = Stage.from_code(args.stage) if args.stage else None
        snap = compile_and_bump(root, promote_stage=st, bump_override=args.bump, dry_run=args.dry_run)
        res = {
            "ok": snap.gatekeeper_passed, "dry_run": args.dry_run,
            "short_version": snap.version.short_format(), "gov_digest": snap.version.gov_digest(),
            "version": snap.version.format(), "merkle_root": snap.merkle_root,
            "violations": [v.model_dump() for v in snap.violations],
        }
        if as_json:
            emit_output(res, True)
        else:
            from didsemver.domain.compiler import get_remediation
            gk_lbl = "[green]PASSED[/]" if snap.gatekeeper_passed else "[red]BLOCKED[/]"
            body = (
                f"[bold]DID-SemVer[/]: [yellow]v{snap.version.short_format()}[/] "
                f"([magenta]{snap.version.gov_digest()}[/])\n"
                f"Full: [cyan]{snap.version.format()}[/]\n"
                f"Gatekeeper: {gk_lbl} ({len(snap.violations)} violations)"
            )
            if snap.violations:
                hints = "\n".join(
                    f"• [red]{v.code}[/] ({v.rule_id or 'GLOBAL'}): {v.message}\n"
                    f"  [cyan]Fix:[/] {get_remediation(v.code, v.rule_id)}"
                    for v in snap.violations[:3]
                )
                body = f"{body}\n\n{hints}"
            emit_panel("Compile", body)
        return 0 if (not args.strict or snap.gatekeeper_passed) else 1

    if args.cmd == "promote":
        from didsemver.domain.compiler import compile_and_bump
        from didsemver.domain.models import Stage

        st_val = args.stage_opt or args.stage
        if not st_val:
            raise ValueError("Target stage is required (e.g. `didsemver promote 0x02-ALP`)")
        snap = compile_and_bump(root, promote_stage=Stage.from_code(st_val))
        emit_output(
            {
                "ok": snap.gatekeeper_passed,
                "short_version": snap.version.short_format(),
                "gov_digest": snap.version.gov_digest(),
                "reason": snap.gatekeeper_reason,
            },
            True,
        )
        return 0 if snap.gatekeeper_passed else 1

    if args.cmd == "demote":
        from didsemver.domain.compiler import compile_and_bump
        from didsemver.domain.models import Stage

        st_val = args.stage_opt or args.stage
        if not st_val:
            raise ValueError("Target lower stage is required (e.g. `didsemver demote 0x03-BET --reason ...`)")
        target_st = Stage.from_code(st_val)
        snap = compile_and_bump(root, demote_stage=target_st, demote_reason=args.reason)
        ok = snap.version.stage == target_st
        emit_output(
            {
                "ok": ok,
                "short_version": snap.version.short_format(),
                "gov_digest": snap.version.gov_digest(),
                "stage": snap.version.stage.code,
                "reason": args.reason,
            },
            True,
        )
        return 0 if ok else 1

    if args.cmd == "diff":
        from didsemver.application.diagnostics import diff_governance
        emit_output(diff_governance(root), True)
        return 0

    if args.cmd == "blast-radius":
        from didsemver.application.diagnostics import compute_blast_radius
        emit_output(compute_blast_radius(root, args.rule_id), True)
        return 0

    if args.cmd == "doctor":
        from didsemver.application.diagnostics import doctor_governance
        res = doctor_governance(root, fix=args.fix, reset_baseline_feature=args.reset_baseline)
        emit_output(res, True)
        return 0 if res.get("healthy") else 1

    if args.cmd == "export":
        from didsemver.application.diagnostics import export_governance_bundle
        res = export_governance_bundle(root, Path(args.output) if args.output else None)
        emit_output(res, True)
        return 0 if res.get("ok") else 1

    if args.cmd == "learn":
        from didsemver.application.learner import learn_invariant
        p = learn_invariant(root, args.id, args.title, args.pattern, args.message, kind=args.kind)
        emit_output({"ok": True, "learned_file": str(p), "rule_id": args.id}, True)
        return 0

    if args.cmd == "index":
        from didsemver.application.learner import write_lean_index
        emit_output({"ok": True, "lean_index": str(write_lean_index(root))}, True)
        return 0

    if args.cmd == "verify":
        from didsemver.adapters.analysis.scanner import scan_governance
        from didsemver.adapters.telemetry.ledger import verify_chain
        snap = scan_governance(root)
        probs = verify_chain(root)
        ok = snap.manifest_state == "valid" and not probs
        res = {"ok": ok, "manifest_state": snap.manifest_state, "ledger_problems": probs}
        emit_output(
            res
            if as_json
            else (
                f"Integrity: {'OK' if ok else 'FAILED'} "
                f"(manifest={snap.manifest_state}, ledger_errors={len(probs)})"
            ),
            as_json,
        )
        return 0 if ok else 1

    if args.cmd == "keys":
        from didsemver.adapters.security.signing import generate_keypair
        if args.key_cmd == "status":
            from didsemver.adapters.security.signing import trust_dir, trusted_key_ids
            kids = trusted_key_ids(root)
            legacy_pub = root / ".agent-gov" / ".keys" / "ed25519.pub"
            pub_path = (
                str(trust_dir(root) / f"{kids[0]}.pub")
                if kids
                else (str(legacy_pub) if legacy_pub.is_file() else None)
            )
            init_ok = bool(kids) or legacy_pub.is_file()
            emit_output({"initialized": init_ok, "key_ids": kids, "public_key": pub_path}, True)
            return 0 if init_ok else 1
        emit_output({"ok": True, "key_id": generate_keypair(root)}, True)
        return 0

    if args.cmd == "resolve":
        from didsemver.domain.compiler import resolve_version
        res = resolve_version(root, args.query)
        out_msg = (
            f"{res['short_version']} ({res['gov_digest']}) -> {res['vector']}"
            if res.get("found")
            else res["error"]
        )
        print(json.dumps(res, indent=2) if as_json else out_msg)
        return 0 if res.get("found") else 1

    if args.cmd == "changelog":
        from didsemver.adapters.git.release import generate_changelog
        txt = generate_changelog(root, write_file=not args.stdout)
        if args.stdout:
            print(txt)
        elif as_json:
            emit_output({"ok": True, "changelog": str(root / "CHANGELOG.md")}, True)
        else:
            print(f"Generated {root / 'CHANGELOG.md'}")
        return 0

    if args.cmd == "docs":
        from didsemver.application.doc_generator import generate_all_docs
        from didsemver.application.swarm.orchestrator import list_receipts
        emit_output({"ok": True, "docs": generate_all_docs(root, receipts=list_receipts(root))}, True)
        return 0

    return 1
