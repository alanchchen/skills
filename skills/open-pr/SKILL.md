---
name: open-pr
description: Open a clean, ready PR from completed work — rebase into ordered commits, deslop diff, write a concise briefing description, and handle single or stacked PRs.
---

# Open PR

Turn completed, verified work into a clean, **ready** PR (never draft).

## 1. Prepare Commits & Clean Diff

- Work from a dedicated worktree/branch off trunk (`main` / `master`).
- Review the diff and remove AI slop: unnecessary comments, debug logs, or unrelated edits.
- Rebase/organize into small, ordered, landable commits using Conventional Commits (`type(scope): subject`, no trailing period — e.g., `feat`, `fix`, `refactor`, `test`, `docs`, `perf`, `chore`). Commit bodies should not restate the subject.

## 2. Write the PR Description

The PR body is a **one-minute briefing** for a reviewer who has the diff — short sentences, no walls of text, keep under ~40 lines. Use `##` headings in this order and drop any section with nothing to say:

- `## Why`: the problem and approach (1–3 short sentences; no SHAs or rebase genealogy).
- `## What changed`: 1–3 short bullets naming real symbols/paths only when they carry the change.
- `## Scope`: always include; 1–3 short items on what it covers and what it deliberately leaves out.
- `## Tradeoffs`: only rejected alternatives a reviewer would otherwise ask about.
- `## Blast Radius`: 1–2 sentences on who/what it touches and why it is safe or risky.
- `## Verification`: 1–3 bullets, each a real run path/command and its outcome.

## 3. Resolve Forge & Create Ready PR

- Detect the forge from `git remote -v` (GitHub → `gh`, GitLab → `glab`) or use the harness's built-in PR tool if available.
- **Size & stacks**: prefer narrow PRs. For a stack, target the parent branch (`--base <parent-branch>`); for independent work, target trunk.
- **Readiness**: open every PR as **ready** (never draft; omit `--draft` in `gh`, set `draft: false` if using a built-in PR tool).
- Post the PR URL, then read and follow `ship-pr` for it without asking. When called from `implement` with Slices left, return to `implement` and let `ship-pr` run alongside.
