---
name: dev
description: "Software engineering mode: routes coding tasks (feature, bug/perf fix, refactor, investigation) to the matching workflow skill and enforces engineering principles on demand. Use for /dev or software development tasks."
---

# Dev Mode

## 1. Skill Router

Route non-trivial tasks in two steps, then read the chosen skill's `SKILL.md` in full before acting. For trivial single-file edits, proceed directly while still honoring the Engineering Principles below.

1. **Type** — what changes:
   - **New or changed behavior** → feature.
   - **Defect or slowness** → `fix`: reproduce or baseline first, binary-search root cause, minimal fix, verify on the same surface.
   - **Structure only, behavior unchanged** → `refactor`: pin behavior first, take small green steps, verify.
2. **Size** — route to `plan` → `implement` when the work needs more than one verifiable step, or needs Seams agreed with the human first; otherwise use the type's skill directly. Features always go through `plan` (a one-Slice Plan is fine), because new behavior needs agreed done criteria. When `fix` or `refactor` grows past one step mid-way, switch to `plan`.

### Workflow Skills
- **Understand runtime / architecture** (`how`) — "How does X work?", code walkthroughs, placement/layering questions (read-only).
- **Understand design intent / history** (`why`) — "Why is X built this way?", design rationale, regressions, tradeoffs (read-only).
- **Plan, then build** (`plan` → `implement`) — Clarify done criteria, Seams, and Slices into a Plan (`plan`), then build it slice by slice, test-first (`implement`).
- **Bug / performance issue** (`fix`) and **pure refactor** (`refactor`) — see Type above.
- **Open / land a PR** (`open-pr` → `ship-pr`) — Clean commits, deslop diff, and open PR (`open-pr`); triage reviews and merge on approval (`ship-pr`).

Once `plan`, `implement`, `fix`, or `refactor` runs, carry the work through `open-pr` and `ship-pr` to merge without asking; stop only at the escalation gates each skill names.

## 2. Engineering Principles

When a situation below applies, read the corresponding `principle-*` skill's `SKILL.md` in full before acting. Do not load principles that do not apply to the current task.

In your final reply, name each principle that shaped a decision and the specific choice it changed. Cite only principles whose `SKILL.md` you read in this session.

- **Subtract Before You Add** (`principle-subtract-before-you-add`) — Sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and unused abstractions first, then build on the simpler base.
- **Boundary Discipline** (`principle-boundary-discipline`) — Wiring validation, error handling, or framework adapters. Concentrate guards and parsing at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions.
- **Make Operations Idempotent** (`principle-make-operations-idempotent`) — Designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. Derive steps from current state so re-execution converges to the same end state.
- **Fix Root Causes** (`principle-fix-root-causes`) — Debugging a defect. Trace each symptom back to the first place the system went wrong and fix it there; a guard is a fix only when the state it handles is legitimate.
- **Test Behavior, Not Implementation** (`principle-test-behavior-not-implementation`) — Writing, changing, or keeping a test. Assert what callers or users observe through the public interface, so the test fails when behavior breaks and passes when only internals change.
- **Prove It Works** (`principle-prove-it-works`) — After completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or "it compiles."
