---
title: "CLI: Git & System"
description: Complete CLI reference for Sovereign Git operations, AI CLI plugin installation, MCP stdio server, and Canvas TUI.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-10
tags: [reference, cli, git, mcp, plugins, tui]
hide:
  - footer
---

# CLI Commands: Git & System

All commands below accept the global flags `--root <path>` (default `.`) and `--json`.

---

## `didsemver git`

Sovereign Git & Conventional Release control plane.

```text
usage: didsemver git [-h] [--root ROOT] [--json] [--action ACTION]
                     [--name NAME] [--path PATH] [--message MESSAGE]
                     [--strategy STRATEGY] [--stage STAGE] [--dry-run]
                     [--sign] [--force]
                     {status,branch,worktree,commit,tag,merge,conflict,log,hooks,commit-template,pr-template,release-notes,release}
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `git_cmd` | `positional` | *required* | Git subcommand (see table below). |
| `--action` | `str` | `list` | Sub-action for `branch` and `worktree`. |
| `--name` | `str` | `None` | Branch name (for `branch`, `worktree`, `merge`). |
| `--path` | `str` | `None` | Worktree directory path or conflict file path. |
| `--message` | `str` | `None` | Conventional Commit message for `commit` (omit or pass `auto` to synthesize from staged files & `SPECS.md`). |
| `--strategy` | `str` | `"invariant-wins"` | Conflict resolution strategy (for `merge`, `conflict`). |
| `--stage` | `str` | `None` | Target governance stage for `release`. |
| `--dry-run` | `flag` | `false` | Preview `commit`, `tag`, or `release` without mutating Git state. |
| `--sign` | `flag` | `false` | GPG/SSH sign commit (`-S`) or annotated tag (`-s`). |
| `--force` | `flag` | `false` | Force branch deletion or tag overwrite. |

### `git_cmd` Subcommands

| `git_cmd` | Description |
| :--- | :--- |
| `status` | Return current branch, HEAD, working-tree state, and governance alignment. |
| `branch` | Manage governed branches (`--action`, `--name`, `--force`). |
| `worktree` | Manage isolated git worktrees (`--action`, `--path`, `--name`). |
| `commit` | Validate (or synthesize if omitted/`auto`) Conventional Commit message + governance gates, attach `Human-Summary:` & vector trailers, then commit. |
| `tag` | Create a DID-SemVer Git tag matching the compiled `MANIFEST.lock` version (`--dry-run`, `--sign`, `--force`). |
| `merge` | Perform a governed merge (`--name`, `--strategy`). |
| `conflict` | Detect and resolve merge conflicts (`--strategy`, `--path`). |
| `log` | Show governed commit history. |
| `hooks` | Install DID-SemVer Git hooks (`commit-msg`, `pre-commit`, `pre-push`, etc.) into `.git/hooks/`. |
| `commit-template` | Generate `.gitmessage` Conventional Commit template. |
| `pr-template` | Generate Pull Request and Release templates populated with affected features and verification evidence. |
| `release-notes` | Generate `RELEASE_NOTES.md` enriched with `human_narrative`, highlights, and `ExecEvidence` verification summary. |
| `release` | Execute end-to-end governed release pipeline (`--stage`, `--dry-run`). |

**Exit code**: `0` on success, `1` if the returned result has `ok: false`.

---

## `didsemver plugin`

Install official MCP configurations, lifecycle hooks, skills, and subagent definitions for supported AI agent CLIs and editors.

```text
usage: didsemver plugin [-h] [--root ROOT] [--json]
                        {antigravity,claude,codex,cursor,kilo,zed,hermes,plugin,all}
```

| Argument | Choices | Description |
| :--- | :--- | :--- |
| `target` | `antigravity`, `claude`, `codex`, `cursor`, `kilo`, `zed`, `hermes`, `plugin`, `all` | Target AI CLI/editor ecosystem, or `all` to install every integration. |

---

## `didsemver mcp`

Run the DID-SemVer MCP JSON-RPC 2.0 stdio server exposing all 30 governance, lifecycle, narration, and swarm tools.

```text
usage: didsemver mcp [-h] [--root ROOT] [--json]
```

Reads newline-delimited JSON-RPC 2.0 requests from `stdin` and writes responses to `stdout`. See [MCP Tools Reference](../mcp-tools.md).

---

## `didsemver tui`

Launch the 24-bit TrueColor Canvas TUI dashboard.

```text
usage: didsemver tui [-h] [--root ROOT] [--json]
                     [--tab {dag,loop,semver,blast,agents}]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--tab` | `choice` | `dag` | Initial dashboard tab (`dag`, `loop`, `semver`, `blast`, `agents`). |
