from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.telemetry.ledger import capture_memory, tail_telemetry, verify_chain
from didsemver.application.adopter.adopt_project import adopt_project
from didsemver.application.diagnostics import compute_blast_radius, diff_governance, doctor_governance
from didsemver.application.generator import (
    add_adr,
    add_feature,
    add_prd,
    add_rfc,
    add_rule,
    add_sop,
    check_feature_tasks,
    deprecate_feature,
    list_features,
    remove_feature,
    update_feature_spec,
)
from didsemver.application.hooks.gatekeeper import evaluate_hook_gate
from didsemver.application.learner import learn_invariant, write_lean_index
from didsemver.application.swarm.leases import acquire_lease, release_lease, sweep_and_list_leases
from didsemver.application.swarm.orchestrator import dispatch_all_features, run_isolated_subagent
from didsemver.domain.compiler import compile_and_bump, resolve_version, validate_governance
from didsemver.domain.models import DidSemVer, Stage
from didsemver.domain.narrator import narrate_version
from didsemver.entrypoints.mcp.server.opt import _opt
from didsemver.entrypoints.mcp.server.req import _req
from didsemver.entrypoints.mcp.server.server_constants import _ROLE_ALIASES


def _handle_tool_call(name: str, args: dict[str, Any], default_root: Path) -> dict[str, Any]:
    root = Path(args.get("root") or default_root).resolve()
    st = Stage.from_code(args["stage"]) if args.get("stage") else None

    if name == "didsemver_scan":
        snap = scan_governance(root, target_stage=st)
        return {
            "short_version": snap.version.short_format(), "gov_digest": snap.version.gov_digest(),
            "version": snap.version.format(),
            "human_summary": narrate_version(snap.version, snap=snap, project_root=root, mode="concise"),
            "profile": snap.profile, "manifest_state": snap.manifest_state, "merkle_root": snap.merkle_root,
            "gatekeeper_passed": snap.gatekeeper_passed, "features": snap.features,
            "rules_count": len(snap.rules), "violations": [v.model_dump() for v in snap.violations],
        }
    if name == "didsemver_resolve":
        return resolve_version(root, _req(args, "query", "identifier", "version"))
    if name == "didsemver_validate":
        snap = validate_governance(root, target_stage=st)
        return {
            "gatekeeper_passed": snap.gatekeeper_passed, "reason": snap.gatekeeper_reason,
            "violations": [v.model_dump() for v in snap.violations],
        }
    if name == "didsemver_compile_bump":
        snap = compile_and_bump(
            root, promote_stage=st, bump_override=args.get("bump_override"),
            dry_run=bool(args.get("dry_run", False)),
        )
        return {
            "short_version": snap.version.short_format(), "gov_digest": snap.version.gov_digest(),
            "version": snap.version.format(),
            "human_summary": narrate_version(snap.version, snap=snap, project_root=root, mode="concise"),
            "gatekeeper_passed": snap.gatekeeper_passed, "merkle_root": snap.merkle_root,
            "violations": [v.model_dump() for v in snap.violations],
        }
    if name == "didsemver_demote":
        target_st = Stage.from_code(_req(args, "stage"))
        reason = _req(args, "reason")
        snap = compile_and_bump(root, demote_stage=target_st, demote_reason=reason)
        return {
            "ok": snap.version.stage == target_st, "short_version": snap.version.short_format(),
            "gov_digest": snap.version.gov_digest(), "stage": snap.version.stage.code, "reason": reason,
        }
    if name == "didsemver_verify_integrity":
        snap = scan_governance(root)
        chain_probs = verify_chain(root)
        return {
            "manifest_state": snap.manifest_state, "ledger_chain_ok": len(chain_probs) == 0,
            "ledger_problems": chain_probs,
        }
    if name == "didsemver_learn_invariant":
        p = learn_invariant(
            root, args["rule_id"], args["title"], args["pattern"], args["message"],
            kind=args.get("kind", "pattern"),
        )
        return {"learned_file": str(p), "rule_id": args["rule_id"]}
    if name == "didsemver_lease":
        act = args.get("action", "list")
        if act in ("acquire", "release") and (not args.get("file_path") or not args.get("session_id")):
            raise ValueError("`file_path` and `session_id` are required for acquire/release")
        if act == "acquire":
            ok, msg = acquire_lease(
                root, args["file_path"], args["session_id"],
                ttl_s=int(args["ttl_s"]) if args.get("ttl_s") is not None else None,
            )
            return {"ok": ok, "message": msg}
        if act == "release":
            return {"released": release_lease(root, args["file_path"], args["session_id"])}
        return {"leases": sweep_and_list_leases(root)}
    if name == "didsemver_blast_radius":
        return compute_blast_radius(root, args["rule_id"])
    if name == "didsemver_list_features":
        return {"features": list_features(root)}
    if name == "didsemver_add_prd":
        return add_prd(
            root, args["title"], problem=args.get("problem", ""), users=args.get("users", ""),
            feature_name=args.get("feature_name", ""),
        )
    if name == "didsemver_add_rfc":
        return add_rfc(
            root, args["title"], summary=args.get("summary", ""), proposal=args.get("proposal", ""),
            status=args.get("status", "draft"),
        )
    if name == "didsemver_add_sop":
        return add_sop(
            root, args["title"], trigger=args.get("trigger", ""), rollback=args.get("rollback", ""),
        )
    if name == "didsemver_add_adr":
        return add_adr(
            root, args["title"], context=args.get("context", ""), decision=args.get("decision", ""),
            consequences=args.get("consequences", ""),
        )
    if name == "didsemver_add_feature":
        fname = _req(args, "feature_name", "name", "feature")
        return {
            "created_files": add_feature(
                root,
                fname,
                force=bool(args.get("force", False)),
                files=args.get("files"),
                tests=args.get("tests"),
                symbols=args.get("symbols"),
                verify_cmd=args.get("verify_cmd", ""),
                constraint=args.get("constraint", ""),
                verification=args.get("verification", ""),
                depends=args.get("depends"),
                ears=args.get("ears"),
                branch=args.get("branch", ""),
                issue=args.get("issue", ""),
                potential_risk=args.get("potential_risk"),
            )
        }
    if name == "didsemver_update_feature_spec":
        fname = _req(args, "feature_name", "name", "feature")
        return update_feature_spec(
            root,
            fname,
            rule_id=args.get("rule_id"),
            files=args.get("files"),
            tests=args.get("tests"),
            symbols=args.get("symbols"),
            verify_cmd=args.get("verify_cmd"),
            constraint=args.get("constraint"),
            verification=args.get("verification"),
            depends=args.get("depends"),
            ears=args.get("ears"),
            branch=args.get("branch"),
            issue=args.get("issue"),
            potential_risk=args.get("potential_risk"),
            check_specs=bool(args.get("check_specs", False)),
            spec_file=args.get("spec_file", "SPECS.md"),
        )
    if name == "didsemver_add_rule":
        fname = _req(args, "feature_name", "name", "feature")
        return add_rule(
            root,
            fname,
            args["rule_id"],
            args["title"],
            target=args.get("target", ""),
            files=args.get("files"),
            tests=args.get("tests"),
            symbols=args.get("symbols"),
            verify_cmd=args.get("verify_cmd", ""),
            potential_risk=args.get("potential_risk"),
            spec_file=args.get("spec_file", "SPECS.md"),
        )
    if name == "didsemver_check_tasks":
        fname = _req(args, "feature_name", "name", "feature")
        return check_feature_tasks(
            root,
            fname,
            tasks=args.get("tasks"),
            all_tasks=bool(args.get("all_tasks", True)),
            check_specs=bool(args.get("check_specs", True)),
        )
    if name == "didsemver_deprecate_feature":
        return deprecate_feature(root, _req(args, "feature_name", "name", "feature"))
    if name == "didsemver_remove_feature":
        return remove_feature(
            root, _req(args, "feature_name", "name", "feature"), archive=bool(args.get("archive", True)),
            force=bool(args.get("force", False)),
        )
    if name == "didsemver_diff":
        return diff_governance(root)
    if name == "didsemver_doctor":
        return doctor_governance(
            root, fix=bool(args.get("fix", False)), reset_baseline_feature=args.get("reset_baseline_feature"),
        )
    if name == "didsemver_adopt":
        return adopt_project(
            root, profile=args.get("profile"), dry_run=bool(args.get("dry_run", False)),
            use_subagents=bool(args.get("use_subagents", False)), runner_cmd=args.get("runner_cmd"),
        )
    if name == "didsemver_dispatch_subagent":
        feat = _opt(args, "feature", "feature_name", "name")
        raw_role = _opt(args, "role", "agent_role") or "feature-implementer"
        role = _ROLE_ALIASES.get(raw_role, raw_role)
        runner = args.get("runner_cmd")
        receipts = (
            [run_isolated_subagent(root, feat, role, runner)]
            if feat
            else dispatch_all_features(root, role, runner)
        )
        return {"receipts": [r.model_dump() for r in receipts]}
    if name == "didsemver_generate_docs":
        from didsemver.adapters.git.release import generate_changelog
        from didsemver.application.doc_generator import generate_all_docs
        from didsemver.application.swarm.orchestrator import list_receipts

        docs_files = generate_all_docs(root, receipts=list_receipts(root))
        res: dict[str, Any] = {"ok": True, "docs_files": docs_files}
        if bool(args.get("include_changelog", True)):
            generate_changelog(root, write_file=True)
            res["changelog"] = str(root / "CHANGELOG.md")
        if bool(args.get("include_index", True)):
            res["lean_index"] = str(write_lean_index(root))
        return res
    if name == "didsemver_promote_pipeline":
        target_st = Stage.from_code(_opt(args, "target_stage", "stage") or "0x03-BET")
        if bool(args.get("check_tasks", False)):
            for f in list_features(root):
                if f.get("status") == "active":
                    check_feature_tasks(root, f["feature"], all_tasks=True, check_specs=True)
        order = [Stage.PRT, Stage.ALP, Stage.BET, Stage.RCD, Stage.PRD]
        results = []
        for s in order:
            if s.order > target_st.order:
                break
            if s == Stage.RCD and bool(args.get("dispatch_consensus", False)):
                for r in ("feature-implementer", "verifier", "security-auditor"):
                    dispatch_all_features(root, r, None)
            snap = compile_and_bump(root, promote_stage=s)
            results.append({
                "stage": s.code,
                "passed": snap.gatekeeper_passed,
                "short_version": snap.version.short_format(),
                "violations": [v.model_dump() for v in snap.violations],
            })
            if not snap.gatekeeper_passed:
                return {"ok": False, "stopped_at": s.code, "steps": results}
        return {"ok": True, "reached_stage": target_st.code, "steps": results}
    if name == "didsemver_capture_memory":
        snap = scan_governance(root)
        write_lean_index(root)
        return capture_memory(
            root, snap.version.format(), "mcp-agent", args["scope"], args["summary"],
            args.get("payload") or {},
        )
    if name == "didsemver_telemetry_tail":
        return {"events": tail_telemetry(
            root,
            limit=int(args["limit"]) if args.get("limit") is not None else None,
        )}
    if name == "didsemver_hook_gate":
        hook_ev = _req(args, "hook_name", "event", "hook")
        ok, reason = evaluate_hook_gate(root, hook_ev, args.get("payload") or {})
        return {"allowed": ok, "hook": hook_ev, "reason": reason}
    if name == "didsemver_narrate":
        snap = scan_governance(root)
        vec = args.get("vector")
        dv = DidSemVer.parse(vec) if vec else snap.version
        return {
            "short_version": dv.short_format(),
            "gov_digest": dv.gov_digest(),
            "vector": dv.format(),
            "concise": narrate_version(
                dv, snap=snap, project_root=root, lang=args.get("lang"), mode="concise",
            ),
            "narrative": narrate_version(
                dv, snap=snap, project_root=root, lang=args.get("lang"), mode="narrative",
            ),
        }
    raise ValueError(f"Unknown tool: {name}")
