# Skills

Personal development skills, from idea to merged PR, usable across repos and agents.

| Skill | Invocation | What it does |
|---|---|---|
| [dev](./skills/dev/SKILL.md) | user / model | Software engineering mode: routes tasks by type and size to the right workflow skill and loads `principle-*` skills on demand. |
| [plan](./skills/plan/SKILL.md) | user | Turn an idea or an issue into a living Plan: clarify done criteria, seams, and the next slice(s), then write it to the Plan store. |
| [implement](./skills/implement/SKILL.md) | user | Implement a Plan one Slice at a time: resume state, build test-first at Seams, verify independently, commit, and handle re-plan or pause safely. |
| [fix](./skills/fix/SKILL.md) | user | Fix a bug or performance issue without a Plan: reproduce or measure baseline first, trace root cause, fix, and verify independently. |
| [refactor](./skills/refactor/SKILL.md) | user | Refactor existing code without changing behaviour: pin behaviour first, take small green steps, and verify. |
| [open-pr](./skills/open-pr/SKILL.md) | user / model | Clean commits, deslop diff, and open a ready PR with a concise briefing description. |
| [ship-pr](./skills/ship-pr/SKILL.md) | user / model | Autonomous PR owner loop: triage high/medium/low reviews, push back or fix, merge on approval, and close out the Plan (escalates on unclear spec, cloud infra, or new 3rd-party services). |
| [how](./skills/how/SKILL.md) | user / model | Explain how a feature, subsystem, or code path works (read-only). |
| [why](./skills/why/SKILL.md) | user / model | Investigate why code or architecture is shaped that way using git history, ADRs, tests, and issues (read-only). |
| [agent-inbox](./skills/agent-inbox/SKILL.md) | user / model | Send and handle file inbox messages across [herdr-core](https://github.com/herdrdev/herdr-core) (`hc`) terminals without touching the user's input box ([details](./docs/agent-inbox.md)). |

## Workflow

```mermaid
flowchart TD
    Start(["Incoming Task"]) --> Explore{"Unfamiliar code?"}
    Explore -- Yes --> HW["/how (runtime flow)<br/>/why (history & constraints)"]
    HW --> Route
    Explore -- No --> Route{"Task type"}

    Route -- "Feature / Large change" --> Plan["/plan<br/>Living Plan in Plan store"]
    Plan --> Impl["/implement<br/>Slice by Slice, TDD at Seams"]
    Impl -- "Plan mismatch" --> Replan["Amend Plan"]
    Replan --> Impl
    Impl -- "Switch task" --> Pause["Pause safely<br/>save state to Plan store"]
    Pause -. "Resume later" .-> Impl

    Route -- "Bug / Perf issue" --> Fix["/fix<br/>Repro or baseline first"]
    Route -- "Pure refactor" --> Refactor["/refactor<br/>Pin behaviour first"]

    Impl -- "Slice / Plan ready" --> OpenPR["/open-pr<br/>Ordered commits, deslop, ready PR"]
    Fix --> OpenPR
    Refactor --> OpenPR

    OpenPR --> Ship["/ship-pr<br/>Autonomous PR owner"]
    Ship --> Review{"Review feedback"}
    Review -- "high / medium valid" --> ShipFix["Fix, verify, push & reply SHA"]
    ShipFix --> Review
    Review -- "wrong / out of scope" --> PushBack["Push back with code/test evidence"]
    PushBack --> Review
    Review -- "low" --> Low["Fix if safe & cleaner, else decline"]
    Low --> Review

    Review -- "Approved & CI green" --> Merge["Merge PR & close out Plan"]

    Impl -. "Unclear spec / Cloud infra /<br/>New 3rd-party service" .-> Human(["Escalate to Human"])
    Ship -. "Unclear spec / Cloud infra /<br/>New 3rd-party service" .-> Human
```

## Usage

No per-repo setup is required: `plan` and `implement` auto-detect OpenSpec (`openspec/`), GitHub (`gh`), or GitLab (`glab`) from the repository (and still honour `.agents/workflow/` if present).

### 1. Explore an unfamiliar codebase (read-only)
- **Understand how it works**: `/how how does billing webhook retry work?`
- **Understand why it was built that way**: `/why why do we clamp batch size to 100 here?`

### 2. Build a feature or large change
1. **Create a living Plan**: `/plan <idea or issue #123>`
   Clarifies **Done means**, **Keep** invariants, **Seams**, and details only the next 1–2 Slices.
2. **Implement through merge**: `/implement`
   - The agent builds Slice after Slice, groups small Slices into one PR and splits large ones into stacked PRs, then runs `open-pr` and `ship-pr` until every PR merges and the Plan is closed.
   - If the Plan meets reality, the agent stops and updates the Plan (`amend the Plan`) before continuing.
   - If you need to switch tasks mid-Slice, tell the agent to pause — it records current state back to the Plan store so you can resume later.

### 3. Fix a bug, perf issue, or pure refactor (no Plan needed)
- **Bug or performance issue**: `/fix <bug description or issue>` (reproduces or measures baseline first).
- **Pure structural refactor**: `/refactor <target module>` (pins behaviour with tests first, keeps behaviour unchanged).

Both continue into `open-pr` and `ship-pr` on their own unless you say not to open a PR.

### 4. Open & ship PRs autonomously
`implement`, `fix`, and `refactor` call these on their own; run them directly for work done outside those skills.
1. **Open a ready PR**: `/open-pr`
2. **Autonomous PR owner loop**: `/ship-pr`
   - Verifies `high` / `medium` / `low` review comments against actual code: fixes valid issues, pushes back with evidence when the reviewer is wrong, polls until approved and green, merges, and archives/closes the Plan.
   - **Human escalation**: the agent stops and asks a human **only** when (1) the spec is unclear, (2) the change touches cloud infrastructure, or (3) the change introduces a new third-party external service.

## Before you install

- **PRs are merged for you.** `/implement`, `/fix`, and `/refactor` go on to open a PR and run `ship-pr`, which merges it once it is approved and CI is green. To stop earlier, say so in the request, for example `/fix <bug>, don't open a PR`.
- **Forge CLI**: `gh` or `glab`, logged in (`gh auth status`, `glab auth status`), for PRs and issue-backed Plans.
- **Node.js**: `plan` and `implement` check Plans with a small script.

## Install

Antigravity (`agy`):

```bash
agy plugin install https://github.com/alanchchen/skills
```

Claude Code:

```
/plugin install alanchchen-skills --marketplace alanchchen/skills
```

Codex and other agents:

```bash
npx skills@latest add alanchchen/skills
```

## Agent inbox (herdr-core)

Bundled in this plugin: [agent-inbox](./docs/agent-inbox.md) lets agents running in [herdr-core](https://github.com/herdrdev/herdr-core) (`hc`) terminals message each other via file inboxes without typing into your input box.

Vocabulary lives in [CONTEXT.md](./CONTEXT.md); decisions in [docs/adr/](./docs/adr/).

## Credits

The workflow and several skills are adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT, © Matt Pocock) and [poteto / pstack](https://github.com/backnotprop/pstack).
