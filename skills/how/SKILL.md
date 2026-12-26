---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, onboarding mental models. Use why for motivation."
---

# How

Explore the codebase to answer "how does X work?" questions. **Strictly read-only**: do not modify any files.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

When your harness supports subagents, spawn one read-only subagent that explores and explains in one pass (otherwise explore directly). Give it the user's question and this brief:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. Use concrete files and symbols, and include a diagram only when it clarifies multi-component flows. You have read-only access to the codebase.

## 2. Present

Present the explanation. Light edits for clarity or context from the conversation are fine. Do not substantially rewrite it.
