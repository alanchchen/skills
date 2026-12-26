---
name: plan
description: Turn an idea or an issue into a living Plan in this repo's Plan store — clarify done criteria, seams, and the next slice(s), then write it.
disable-model-invocation: true
---

# Plan

Turn an idea into a **living Plan** — the hand-off the implement skill builds from, in a fresh session with none of this conversation. A Plan is expected to evolve as implementation uncovers reality. Every Plan satisfies the **Plan contract**:

- **Acceptance criteria** — what **Done means** (observable outcomes from the user's perspective) and what **Keep** constraints must not break
- **Seams** — the public interfaces where tests observe that behaviour; implement writes tests only here
- **Slices** — tracer-bullet vertical slices, each verifiable on its own, in dependency order

Read `.agents/workflow/plan-store.md` if it exists; otherwise auto-detect the **Plan store** from the repo:

- `openspec/` at the repo root (and `openspec --version` runs) → read `references/plan-store-openspec.md`
- Otherwise check `git remote -v`: GitHub (`gh`) → `references/plan-store-github.md`; GitLab (`glab`) → `references/plan-store-gitlab.md`
- If ambiguous or neither is available, ask the user which Plan store to use.

When fetching an issue reference, read `.agents/workflow/issue-tracker.md` if present; otherwise auto-detect from `git remote -v` (`references/issue-tracker-github.md` or `references/issue-tracker-gitlab.md`).

## 1. Gather

- When the user passes an issue reference, fetch it as the resolved issue tracker describes and state its title.
- Read `CONTEXT.md` (or `CONTEXT-MAP.md` and the contexts it lists) and the ADRs under `docs/adr/` when they exist. Write the Plan in their vocabulary and within their decisions; this skill reads them and leaves them as they are.
- With an OpenSpec Plan store, read the main specs of the capabilities the idea touches.

## 2. Clarify

Explore the relevant code first to answer factual questions yourself. Then ask only the key decisions needed to unblock the next step (focus on **Done means**, **Keep** constraints, and genuine ambiguities — skip exhaustive upfront questioning).

When requirements are still fuzzy and hard to slice upfront, propose starting with a single exploratory **Spike / Tracer Bullet** Slice to learn by building, rather than forcing a full breakdown prematurely.

## 3. Acceptance criteria and Seams

Propose both together:

- **Acceptance criteria**: concrete, observable **Done means** outcomes and **Keep** invariants.
- **Seams**: prefer existing seams to new ones, and the highest seam that can observe the behaviour. The fewer seams the better — the ideal is one. Name each seam's public interface and which criteria it observes.

Done when the user approves both lists.

## 4. Slices (Rolling-wave)

Break the work into **tracer bullets**:

- Each Slice cuts a narrow but complete path through every layer it needs (schema, API, UI, tests) — vertical, never one layer at a time.
- Each Slice is verifiable on its own: inspect the repo's real tooling (`package.json`, `Makefile`, `go.mod`, `pyproject.toml`, etc.) first and write concrete, runnable commands + expected evidence in **Verification**. **Tests alone are not sufficient verification** — cover each applicable surface:
  - `Verify, unit.`: exact unit/integration test command at the agreed **Seam**.
  - `Verify, live.`: real runtime check on the matching surface (CLI run, API call, or UI/browser smoke run — or `n/a: <reason>` if purely internal).
  - `Verify, perf.` (when performance-sensitive): Metric, Probe command, Baseline, and Rule.
  - Typecheck, lint, compile-only checks, or vague prose ("manually verify") are never sufficient on their own.
- Evidence-gated tasks: each task/checkbox names the evidence required — *"check a box only when its evidence exists."*
- Each Slice fits one fresh context window.
- Order Slices so every Slice comes after the Slices it depends on, and record those blocking edges.
- **Detail only what's next**: specify full details (deliverable, Seam, Verification) for **the next 1–2 Slices**. Later Slices can remain rough outline items (title + goal) to be refined just-in-time as earlier Slices land.

A **wide refactor** — one mechanical change whose blast radius breaks call sites across the codebase at once — runs as expand–contract instead: expand (add the new form beside the old), migrate call sites in batches sized by blast radius, each its own Slice blocked by the expand, then contract (delete the old form) in a Slice blocked by every batch.

Present the Slices as a numbered list and confirm granularity and dependencies with the user. Done when the user approves the breakdown.

## 5. Write

"Write the Plan" as the Plan store describes, placing each contract item where it says (mark later rolling-wave outline Slices with `[outline]` so they are recognized as unexpanded). When the Plan started from an issue, reference that issue from the Plan.

Then "check the Plan contract" **and** run `node scripts/check-plan.mjs --openspec <change-dir>` (or `--file <plan.md>` for issue-backed Plans). Done when both pass.

## 6. Hand off

Give the user the Plan reference and its location, and suggest starting the implement skill on it in a fresh session. The Plan carries everything implement needs; this conversation stays behind.
