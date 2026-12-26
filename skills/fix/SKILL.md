---
name: fix
description: Fix a bug or performance issue without a Plan — reproduce or measure baseline first, binary-search root cause with runtime evidence, apply the smallest justified fix, and verify on the same surface.
disable-model-invocation: true
---

# Fix

**You own this task. Plan, review, verify.**

Be scientific. Every shipped line traces to runtime evidence. Belt-and-suspenders that "might help" is a hypothesis, not a fix — it does not ship. When evidence refutes a hypothesis, revert what it motivated. The smallest change the evidence justifies ships, nothing more.

## 1. Reproduce or Measure First

- **Bug**: reproduce it yourself on the matching surface before touching code. Ask the user only with a stated, specific reason you cannot reach the target surface, and only after driving it as far as it goes. If it won't reproduce directly, synthesize the trigger, tighten conditions, or instrument until it fires.
- **Performance issue**: capture a repeatable baseline measurement on the matching surface before touching code. Tie every fix to a measurement — don't read source instead of measuring, and don't claim a perf ceiling without running it first.

## 2. Binary-Search the Cause

- Form candidate hypotheses, then rule them out until one survives. Seed them by tracing the affected subsystem directly and using `why` for regression history.
- Each pass, take the split that cuts the most remaining problem space, get runtime evidence, and eliminate.
- When program state is unclear, add instrumentation or logging and read it as the code runs. **Don't guess.**
- Confirm the surviving *mechanism* with runtime evidence before planning the fix.

## 3. Plan & Apply the Minimal Fix

- If the fix crosses a module/function boundary, map out the boundary impact before editing.
- For performance issues, try the optimization mantras in order (cheapest first) and stop once an earlier one meets the target: (1) don't do it (stop unused work rather than cheapening it), (2) do it, but don't do it again, (3) do it less, (4) do it later, (5) do it when they're not looking, (6) do it concurrently, (7) do it cheaper.
- Apply the smallest change the evidence justifies. If the fix turns out to require a multi-session architectural redesign, stop and switch to `plan`.

## 4. Verify on the Same Surface

- Confirm the original repro now passes (or the exact baseline benchmark shows measurable improvement without breaking behaviour).
- "Inconclusive" or wrong-surface is not a pass — flag it. Unit tests alone show branch behavior, not bug absence.
- When subagents are available, run an independent verification pass on the diff and repro output.

## 5. Stage Ordered Commits

- When the bug has a cheap local test path, stage commits so the failing repro/regression test lands before the fix in git history (failing test first, fix on top). Skip when the test would be expensive, integration-heavy, or unclear.

Then read and follow `open-pr` and `ship-pr` without asking, unless the user said not to open a PR.

**Reply:** what was broken, root cause, fix, and how you verified (paste failing-then-passing repro output verbatim, or `baseline -> post-fix (delta)` for performance issues).
