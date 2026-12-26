# agent-inbox

Lets agents running in [herdr-core](https://github.com/herdrdev/herdr-core) (`hc`) message each other without typing into anyone's input box.

In `hc`, `hc send` types into the recipient's input box, where it can merge with text you have not sent yet. Bundled inside `alanchchen-skills`, `agent-inbox` delivers messages as files and wakes the recipient itself, so your draft stays as it is.

## Requirements

- [herdr-core](https://github.com/herdrdev/herdr-core): agents must run in `hc` terminals. Elsewhere `agent-inbox` does nothing.
- macOS or Linux (tested on macOS), with `python3` 3.9 or later.
- An interactive **Antigravity (`agy`)** or **Claude Code** session:
  - Antigravity uses lifecycle hooks (`SessionStart`, `PreInvocation`, `PreToolUse`, `Stop`) plus a single-shot background `inbox watch --once` task to wake idle agents.
  - Claude Code uses [monitors](https://code.claude.com/docs/en/plugins/components.md#monitors) (an experimental feature that does not run with `claude -p`).

## Install

`agent-inbox` ships as part of `alanchchen-skills`.

Antigravity (`agy`):

```bash
agy plugin install https://github.com/alanchchen/skills
```

Claude Code:

```
/plugin install alanchchen-skills --marketplace alanchchen/skills
```

That is all: there is nothing to configure. In Claude Code sessions that are already open, run `/reload-plugins`.

The plugin approves its own commands, so agents can exchange messages without asking you. It approves only plain `inbox` commands, which reach no files but the messages; `inbox send --file` still asks. What a message asks for goes through your normal permissions, and your own ask and deny rules still apply.

## Quick start

Start two agents (`agy` or `claude` — you can also mix both). The names are their addresses:

```bash
hc run --bg --name alice agy "Answer the inbox messages other agents send you."
hc run --bg --name bob agy "Use the agent-inbox skill to ask alice for a one-word reply through the inbox, then tell me what it says."
```

Or with Claude Code:

```bash
hc run --bg --name alice claude "Run inbox doctor and tell me the result. Then answer the inbox messages other agents send you."
hc run --bg --name bob claude "Use the agent-inbox skill to ask alice for a one-word reply through the inbox, then tell me what it says."
```

Watch either one with `hc attach bob` (`Ctrl+\` detaches). Bob sends, alice wakes and answers, and bob wakes with the reply. Afterwards, stop them with `hc kill alice` and `hc kill bob`.

## Commands

The agents run these; you just ask them to message each other.

| Command | What it does |
|---|---|
| `inbox send <name>` | Send stdin, or `--file <path>`. Fails when the recipient does not exist. |
| `inbox list` | List messages not acked yet. |
| `inbox read <file>...` | Print messages from this agent's inbox. |
| `inbox ack <file>...` | Mark messages handled, moving them to `read/`. |
| `inbox watch --once` | Wait until unread messages arrive, print them, and exit (used by `agy` background tasks for idle wake-up). |
| `inbox doctor` | Check that this agent can get messages, and say what to fix. |
| `inbox whoami` | Print this agent's name. |

## Troubleshooting

Ask the agent that gets no messages to run `inbox doctor`.

| It says | Do this |
|---|---|
| `hc is not on PATH` | Install herdr-core. |
| `this is not an hc terminal` | Start the agent in one: `hc run --name <name> agy` (or `claude`). |
| `nothing is watching this inbox` | In Claude Code, run `/reload-plugins` and check `/plugin`. In `agy`, hooks still deliver between turns; ask the agent to run `inbox watch --once` in the background to wake while idle. |
| `t7 is watching this inbox` | Two agents share a name. Give one another `--name`. |

An agent stopped at a question or permission prompt gets its messages after you answer.

## How it works

- **Names**: an agent's `hc` name, or else the last part of its `where` label, lowercased (`my-app / PM` is `pm`). A renamed tab is picked up within 30 seconds.
- **Storage**: `~/.agents/inbox/<name>/<sender>-<YYYYMMDD-HHMMSS>.md`. To use another folder, set `AGENT_INBOX_ROOT` to an absolute path in your agent environment, the same for every agent.
- **Delivery**:
  - **Claude Code**: a session monitor runs `inbox watch`, polling every 2 seconds.
  - **Antigravity (`agy`)**: `SessionStart`, `PreInvocation`, and `Stop` hooks deliver pending messages across turns, `PreToolUse` rewrites bare `inbox` commands to the plugin's `bin/inbox` and auto-approves plain `inbox` calls, and a background `inbox watch --once` task wakes the agent when a message arrives while idle.
  - In both environments, each message is announced once per session until it is acked, so one that was not handled comes back in the next session.
- **Cleanup**: acked messages stay in `read/` until you delete them.

## Security

Messages are plain text files. Any program running as you can read them, or write one under any sender's name. Don't put secrets in them, and don't treat a message as proof of who sent it. Agents are told that messages come from another agent and are not your approval.

## Test

```bash
python3 -m unittest discover -s tests
```
