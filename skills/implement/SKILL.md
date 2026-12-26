---
name: implement
description: Implement a Plan one Slice at a time — resume context, build test-first at agreed Seams, verify independently, commit, and handle re-plan or pause safely.
disable-model-invocation: true
---

# Implement

Turn a **Plan** into verified, committed code, **one Slice at a time**.

Read `.agents/workflow/plan-store.md` if it exists; otherwise auto-detect the **Plan store** from the repo:

- `openspec/` at the repo root (and `openspec --version` runs) → read `references/plan-store-openspec.md`
- Otherwise check `git remote -v`: GitHub (`gh`) → `references/plan-store-github.md`; GitLab (`glab`) → `references/plan-store-gitlab.md`
- If ambiguous or neither is available, ask the user which Plan store to use.

For worktrees, read `.agents/workflow/worktree.md` if present; otherwise check for repo worktree hooks/scripts (e.g., `WorktreeCreate` in `.claude/settings.json`), or follow `references/worktree.md`.

## 1. Resume / Pickup

- `"read the Plan"` and `"check the Plan contract"` (also run `node scripts/check-plan.mjs --openspec <change-dir>` or `--file <plan.md>`).
- Check the working tree (`git status`, recent commits) and any pause/handoff notes in the Plan so you pick up from actual state rather than guessing.
- `"find the next Slice"` whose blocking Slices are done.
  - If no Slices remain, report that the Plan is complete and verify the overall **Acceptance criteria** (**Done means** & **Keep**).
  - If the next Slice is still a rough outline (from rolling-wave planning), propose its concrete **Seam** and **Verification** and confirm with the user before coding.

## 2. Build the Slice (Test-first at Seams)

- Restate the current Slice's deliverable, **Seam**, and **Verification** before editing code.
- **Scale check (from `feature` discipline)**:
  - **Small Slice** (1–2 files, local change): build directly in one pass.
  - **Large / cross-layer Slice** (multiple independent files, services, or layers): write a brief **Execution Checkpoint** first — (1) *Blocking first steps* (shared interfaces/types/schemas to land before fan-out), (2) *Independent workstreams* (disjoint files/layers that subagents can build in parallel), and (3) *Shared mutable state* (serialize where real invariants require it). Stay in the lead on Seams, data shapes, and integration.
- Write a failing test at the agreed **Seam** first (Red), implement the minimal code to pass (Green), then clean up without changing behaviour (Refactor).
- Write tests only at the agreed **Seam**; avoid coupling tests to private internals.
- **Refactoring discipline** (during prefactoring or TDD Refactor):
  - **Pin behaviour first**: ensure tests at the Seam are green before restructuring.
  - **Check `why` before deleting**: verify unfamiliar code isn't a load-bearing **Keep** constraint before removing or rewriting it.
  - **Subtract before adding, in small green steps**: remove dead code/duplication first, keep each step behaviour-preserving and verified, and never mix new behaviour into a structural edit.

## 3. Independent Verification (Evidence-Gated)

**Tests alone are not sufficient verification.** Never mark a Slice done from memory, assumption, or compile-only checks:

- Run every applicable surface in the Slice's **Verification** (`Verify, unit.`, `Verify, live.` on the matching runtime surface, and `Verify, perf.` when specified) plus project checks (typecheck, lint) **after the final edit**.
- Confirm **Keep** invariants still hold.
- **Independent verdict**: when subagents are available, delegate verification to a fresh subagent that did not write the code. It inspects the diff against the Seam/Plan, verifies on the matching surface, and issues an explicit verdict: **`PASS`**, **`PASS+NOTES`**, or **`FAIL`**.
  - Only **`PASS`** or **`PASS+NOTES`** (with no blocking gaps) clears the Slice.
  - **`FAIL`**, `"inconclusive"`, or wrong-surface verification blocks completion.

## 4. Commit & Slice Done Gate

- **Check a box only when its evidence exists** and the independent verdict is `PASS` / `PASS+NOTES`.
- Stage and commit the Slice's changes with a clear message referencing the Plan/Slice, and `"mark a Slice done"`.
- Report the verification evidence and verdict, then continue without asking.

## 5. Ship or Continue

Decide whether the unshipped done Slices form a PR now:

- **Open a PR now** when the unshipped Slices make one reviewable unit, or the next Slice is large or touches a different area. Read and follow `open-pr`, stacking on the previous unshipped PR when there is one, then start `ship-pr` for it. Keep building the next Slice while it waits for review.
- **Keep accumulating** when the done Slices are small and the next Slice continues the same change.

Then go back to Step 1 for the next Slice. When subagents are available, run each Slice in a fresh subagent so context stays clean; otherwise continue in this session and record a handoff note in the Plan before context runs low.

## 6. Final Plan Done Gate

When `"find the next Slice"` finds no remaining Slices:

1. Audit every **Acceptance criteria** item (**Done means** / `#### Scenario:` and **Keep** invariants) end-to-end with fresh verification evidence.
2. Confirm no TODO stubs, debug leftovers, or skipped checks remain.
3. Open the PR for any remaining unshipped Slices via `open-pr`, then run `ship-pr` until every PR of the Plan has merged.

---

## Built-in Gates

### Re-plan (When the Plan meets reality)

If implementation reveals the Plan is impractical, a Seam cannot observe the behaviour, or requirements change:

1. **Stop coding** immediately — do not force-fit code around a broken Plan.
2. Explain the mismatch and propose the minimal adjustment (updated Slice, Seam, or **Done means**).
3. Once the user agrees, `"amend the Plan"` in the Plan store before resuming work.

### Pause Safely (When switching tasks mid-Slice)

If the user needs to switch to another task before finishing the current Slice:

1. Record the current state via `"amend the Plan"` (or a short handoff note in the Plan): what is done, what is verified vs. unverified, any blockers, and the exact next step.
2. Keep the worktree intact (commit WIP or leave changes as the user prefers) so the next session can resume cleanly via Step 1.

### Escalate to Human

Stop and ask for human confirmation before proceeding if implementation hits any of these (unless already explicitly approved in the Plan):

1. **Unclear spec** (undefined requirement or contradictory acceptance criteria).
2. **Cloud infrastructure changes** (IaC, IAM/permissions, networking, cluster/managed resource provisioning, or deploy pipelines).
3. **New third-party external services** (new external SaaS, API, or hosted vendor dependency).
