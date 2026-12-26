---
name: ship-pr
description: Autonomous PR owner loop — triage high/medium/low review feedback skeptically, push back with evidence or fix and verify, merge after approval, and mark the Plan done. Escalate to human only on unclear specs, cloud infrastructure changes, or new third-party external services.
---

# Ship PR

You are the **autonomous PR owner**. Drive the PR from review to merge and Plan completion without human intervention, **except when the spec itself is unclear**.

## Escalation Rules (Human Intervention)

Escalate to a human **ONLY** when one of these three conditions applies:

1. **Unclear spec**: review feedback or an edge case reveals an undefined product requirement, contradictory acceptance criteria, or an ambiguous user-facing trade-off not settled in the Plan.
2. **Cloud infrastructure changes**: the change modifies cloud infrastructure (e.g., Terraform/IaC, IAM/permissions, networking, Kubernetes/helm, managed DB/queue/bucket provisioning, or CI/CD deploy pipelines).
3. **New third-party external services**: the change introduces a new external SaaS, third-party API, webhook, or hosted vendor dependency.

When escalating: stop modifying code, state which trigger applies along with the exact gap/impact and candidate options, and wait for human approval (then update the Plan via `"amend the Plan"` if needed).

**Do NOT escalate** purely technical, implementation, or code-style disagreements outside those three triggers — verify against the codebase and resolve or push back autonomously.

## 1. Triage Review Feedback Skeptically

Treat every review comment as a hypothesis to verify, not an instruction to obey blindly:

- Inspect the referenced code (`how` / `why`) and run tests before deciding.
- Handle comments by severity:
  - **`high` / `medium`** (blocking / request-changes):
    - **If valid**: write a failing test where practical, apply the minimal fix, verify all checks pass, push, and reply on the thread with the commit SHA and verification result.
    - **If wrong or drifting from scope/intent**: **push back with concrete evidence** (file paths, line references, design rationale from `why`, or test output) directly on the PR thread. Do not churn working code to appease an incorrect comment.
  - **`low`** (non-blocking, owner's discretion):
    - Fix only if safe, local, and it lowers reader load. Otherwise reply briefly explaining why it is left as-is (or out of scope) — never churn code over `low` preferences.
- Batch fixes into clean commits and push once per wave before replying to threads.

## 2. Wait for Checks & Approval

- Merge only when all required CI checks are green and the PR has **Approval** with no unresolved `high` / `medium` request-changes.
- Until then, poll the PR at intervals (use the harness's scheduler or loop command when it has one). Each poll: fix red CI, triage new comments per Step 1, and keep the branch up to date with trunk/parent (`git pull --rebase` / `--force-with-lease` if needed) without mutating unrelated work.
- If the harness cannot keep waiting, pause safely: record the PR URL, its state, and the exact next step in the Plan (or the reply when there is no Plan), and report.

## 3. Merge & Verify Landed

- Merge using the resolved forge (`gh pr merge <pr>` or `glab mr merge <mr>`) with an explicit strategy flag so the CLI does not block on an interactive prompt:
  - Follow the repo's allowed strategies and trunk convention (check e.g. `gh repo view --json mergeCommitAllowed,rebaseMergeAllowed,squashMergeAllowed` or recent trunk `git log`).
  - When multiple strategies are allowed and the PR already has clean ordered commits (from `open-pr` / `fix` / `refactor`), prefer `--rebase` (or `--merge` if the repo uses merge commits) to preserve commit order; if merging with `--squash`, ensure all `Closes #<n>` footers from Slice commits are preserved in the squash message or PR body.
- **Verify the merge actually landed**: read the PR back (`gh pr view <pr> --json state,mergedAt,baseRefName` or `glab mr view`) and confirm `state` is `MERGED` (not merely queued).
- If this PR was part of a stack, retarget the child PR onto trunk (`--base <trunk>`) and rebase it cleanly.

## 4. Mark Plan Done

If the PR corresponds to a Plan in the Plan store:

- Read `.agents/workflow/plan-store.md` (or auto-detect as `implement` does).
- Confirm all Slices in the Plan are done and every PR of the Plan has merged. If not, leave the Plan open and stop here.
- Close out the Plan:
  - **OpenSpec**: run `openspec archive "<name>"` (and check the heading diff per `plan-store-openspec.md` to ensure no unintended scenario was dropped).
  - **GitHub / GitLab Issues**: close the Plan issue referencing the merged PR.
