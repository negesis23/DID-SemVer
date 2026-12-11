---
title: Sovereign Git & Conventional Releases
description: Enforce Conventional Commits 1.0.0 with custom types, install Git hooks, generate NLG-narrated CHANGELOG.md and RELEASE_NOTES.md, and run governed releases.
status: stable
owner: "@didsemver/maintainers"
last_reviewed: 2026-12-11
tags: [guides, git, conventional-commits, releases, changelog]
hide:
  - footer
---

# Sovereign Git & Conventional Releases

DID-SemVer treats Git history as an enforceable extension of your governance plane. By combining **Conventional Commits 1.0.0**, fail-closed Git hooks, automatic SemVer bump calculation, and the **Deterministic NLG Narrator**, every tag and release note is cryptographically tied to AST and stage-gate evidence.

---

## 1. Conventional Commits 1.0.0 & Custom Types

DID-SemVer parses commit headers using Conventional Commits 1.0.0 syntax:

```text
<type>(<optional-scope>)[!]: <description>
```

Out of the box, `git.conventional_types` in `.agent-gov/config.yaml` allows:

`feat`, `fix`, `sec`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `revert`, `style`, `release`

### Adding Custom Commit Types (`git.extra_conventional_types`)

To allow domain-specific commit types (e.g., `infra`, `hotfix`, `schema`) without editing DID-SemVer source code, add them to `.agent-gov/config.yaml`:

```yaml
git:
  command_timeout_s: 20
  log_limit: 15
  changelog_max_commits: 50
  changelog_max_releases: 25
  commit_header_max_chars: 100
  extra_conventional_types:
    - infra
    - hotfix
    - schema
```

### Automatic SemVer Bump Mapping

- `feat` -> **MINOR** bump
- `fix`, `sec`, `perf`, `refactor`, etc. -> **PATCH** bump
- `!` after type/scope (e.g. `feat(api)!: ...`) or a `BREAKING CHANGE:` footer -> **MAJOR** bump

---

## 2. Installing Sovereign Git Hooks & Templates

Install the managed Git hooks (`pre-commit`, `prepare-commit-msg`, `commit-msg`, `pre-push`, `post-merge`) and repository templates:

```bash
didsemver git hooks
didsemver git commit-template
didsemver git pr-template
```

What the hooks enforce:
- **`pre-commit`**: Scans staged changes for secret leaks and blocks direct tampering with `protected_gov_paths`.
- **`prepare-commit-msg`**: For interactive `git commit` without `-m`, pre-fills a synthesized Conventional Commit header derived from staged files and bound `SPECS.md` rules (falling back to `.gitmessage`).
- **`commit-msg`**: Routes commit messages through `didsemver hook GitCommitMsg` to validate Conventional Commits 1.0.0 compliance and header length (`commit_header_max_chars`, default `100`).
- **`pre-push`**: Verifies `MANIFEST.lock` signature and `LEDGER.jsonl` hash-chain integrity before pushing tags or branches.

---

## 3. Governed Commits, Branches, Worktrees & Conflict Resolution

Use `didsemver git` subcommands to keep Git operations aligned with governance state:

```bash
# Inspect repository status and governed commit log
didsemver git status
didsemver git log

# Create or switch branches and isolated worktrees
didsemver git branch --action create --name feat/billing-idempotency
didsemver git worktree --action add --path ../wt-billing --name feat/billing-idempotency

# Commit with explicit message (human-first priority) + GPG/SSH signing
didsemver git commit --message "feat(billing): add idempotent charge" --sign

# Omit --message (or pass --message auto) to synthesize from staged files & SPECS.md
didsemver git commit --dry-run
```

If a merge produces conflicts, `didsemver git conflict` inspects or resolves them deterministically:

```bash
didsemver git merge --name feat/billing-idempotency
didsemver git conflict --path src/billing/service.py --strategy invariant-wins
```

---

## 4. `CHANGELOG.md` & `RELEASE_NOTES.md` with NLG Narrative Headers

Both `CHANGELOG.md` and `RELEASE_NOTES.md` automatically invoke the **Deterministic NLG Narrator** (`narrate_version(..., mode="narrative")`) to prepend a human-readable executive summary header above the structured commit and receipt breakdown.

Generate or preview them at any time:

```bash
# Write Keep-a-Changelog 1.1.0 CHANGELOG.md (or print to stdout)
didsemver changelog
didsemver changelog --stdout

# Generate RELEASE_NOTES.md with NLG narrative header, full Layer-2 vector, and Merkle root
didsemver git release-notes
```

Each release entry includes:
1. **NLG Narrative Header**: Stage intro, Layer-1 SemVer, semantic verb, affected `FEAT_*` modules, K3 spec citations, provenance (tickets/branches/commits), K1/K2 versions, execution evidence count, and Merkle proof.
2. **Grouped Conventional Commits**: Categorized into Breaking, Added (`feat`), Fixed (`fix`), Security (`sec`), and Changed.
3. **What's New, Evidence & Cryptographic Metadata**: `RELEASE_NOTES.md` includes commit/EARS highlights and the `ExecEvidence` verification table (`cmd`, `exit_code`, `duration_ms`, `output_sha256`), while `CHANGELOG.md` falls back to `RuleNode.title` and `constraint` when no `feat:` commits exist yet. Every `git commit` also attaches `Human-Summary:`, `DID-SemVer-Short:`, `DID-SemVer-Vector:`, and `Merkle-AST:` trailers.

---

## 5. Executing a Governed Release (`didsemver git release`)

When your repository is ready to tag and publish a release for a target stage (e.g., `0x04-RCD` or `0x05-PRD`), run:

```bash
# Preview the release without creating Git tags or commits
didsemver git release --stage 0x05-PRD --dry-run

# Execute the full governed release (compile + changelog + release-notes + signed Git tag)
didsemver git release --stage 0x05-PRD --sign
```

`didsemver git release` performs the entire release sequence atomically:
1. Evaluates stage gates and compiles/signs `MANIFEST.lock` + `LEDGER.jsonl`.
2. Regenerates `CHANGELOG.md` and `RELEASE_NOTES.md` with NLG narrative headers.
3. Creates the SemVer 2.0.0 Git tag (`v<version>`, optionally GPG/SSH signed with `--sign`; use `--force` only when intentionally re-tagging).

---

## Related Guides

- [Deterministic NLG Narrator & Lexicon](narrator-and-lexicon.md)
- [CI/CD Quality Gates](ci-cd-gates.md)
- [Swarm, Leases & Watchdog](swarm-and-worktrees.md)
