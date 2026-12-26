---
name: refactor
description: Refactor existing code without changing behaviour — pin the behavior contract first, subtract before adding, move in small green steps, prove equivalence, and confirm reduced reader load.
disable-model-invocation: true
---

# Refactor

**You own the contract. The structure changes. The behavior does not.** Distinct from Feature (`plan` -> `implement`), which adds behavior, and Bug fix (`fix`), which corrects it.

If cleanup reveals a missing feature or a real bug, split it out and ship the structural change first against the pinned contract. A redesign is allowed, but name it and route to `plan` if it adds/changes behavior. Large or cross-cutting structural work belongs to `plan` (expand–contract); this skill is for focused-to-medium refactors.

## 1. Pin the Behavior Contract First

- Run `how` over the affected subsystem to learn the contract, and `why` if the code looks intentional or defensive so you don't drop load-bearing constraints.
- Write a characterization test, snapshot, or equivalence harness that captures current behavior **before** any structure moves. If the area has no coverage, write the pin before touching structure. **Type check and lint are not a pin.**

## 2. Name the Target Shape

- Boring code stays when the shape is already clear and local. The reshape must delete branches or invalid states, not add indirection.
- State what the module layout, types, and call graph should be if built today.

## 3. Subtract Before You Add

- Delete dead code, collapse one-caller wrappers, drop redundant validators, and remove orphan references before introducing the new shape.
- The smallest change that reaches the target shape ships. A speculative cleanup that "might help" gets reverted.

## 4. Move in Small Behavior-Preserving Steps

- Keep the pin green at every step.
- For API reshapes, migrate every caller and delete the old API in the same wave — no compatibility shims, no parallel old-and-new paths (unless doing a wide expand–contract via `plan`).
- Spot-check every rename against actual files (renames silently miss usages in strings, prose, and back-references).

## 5. Prove Equivalence & Reader-Load Delta

- Prove behavior is unchanged on the real artifact, not "it compiles" (equivalence check, recorded baseline replay, or smoke run on the matching surface).
- **Confirm the change is worth keeping**: the success measure is **reduced reader load**. If the diff does not lower reader load somewhere, revert it.

## 6. Ordered Commits

- Organize into small ordered commits (subtraction commit, then the reshape, then any follow-on cleanup), each keeping the pin green.

Then read and follow `open-pr` and `ship-pr` without asking, unless the user said not to open a PR.

**Reply:** the structure that changed, the pin held against, the equivalence proof, the reader-load delta, and what shipped vs. what got reverted. No new behavior.
