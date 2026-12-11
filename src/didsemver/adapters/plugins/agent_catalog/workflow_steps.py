from __future__ import annotations


def _workflow_steps(name: str, cli_str: str) -> list[str]:
    if name == "didsemver-orchestrator":
        return [
            "1. Use `didsemver_scan` to inspect current stage, features, and violations.",
            "2. Create/update governance specs via `didsemver_add_prd`, `didsemver_add_adr`, "
            "`didsemver_add_feature`, `didsemver_update_feature_spec`, and "
            "`didsemver_add_rule` (never hand-edit `.agent-gov/` YAML).",
            "3. Implement real non-stubbed code and named test functions with real assertions.",
            "4. Run `didsemver_promote_pipeline(target_stage='0x03-BET', check_tasks=True)`.",
            "5. Commit all files (`git add . && git commit -m 'feat(scope): summary'`) BEFORE `git release`.",
            f"6. Dispatch 3/3 consensus via `didsemver_dispatch_subagent` "
            f"(`feature-implementer`, `verifier`, `security-auditor`), then run `{cli_str} git "
            f"release --root . --stage 0x05-PRD`.",
        ]
    if name == "didsemver-devops-releaser":
        return [
            "1. Verify `git status --short` is clean (commit all source, test, and "
            "`.agent-gov/` files BEFORE releasing; if stuck at `0x04-RCD`/`0x05-PRD`, run "
            "`didsemver_demote(stage='0x03-BET', reason='Commit before release')`).",
            "2. Run `didsemver_check_tasks` so 100% of `SPECS.md` and `TASKS.md` checkboxes are `[x]`.",
            "3. Dispatch 3/3 subagent consensus (`feature-implementer`, `verifier`, "
            "`security-auditor`) via `didsemver_dispatch_subagent`.",
            f"4. Run `{cli_str} git release --root . --stage 0x05-PRD` and confirm "
            f"`didsemver_verify_integrity` returns `manifest_state: valid`.",
        ]
    return [
        f"1. Inspect state with `didsemver_scan` or `{cli_str} status --root . --json`.",
        f"2. Execute role `{name}` strictly within `.agent-gov/` constraints and prefer "
        f"`didsemver_*` MCP tools over manual `.agent-gov/` edits.",
        f"3. Verify gates pass with `didsemver_validate` / `{cli_str} compile --root . --strict --json`.",
    ]
