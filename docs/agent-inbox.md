# agent-inbox

Lets agents running in [herdr-core](https://github.com/herdrdev/herdr-core) (`hc`) message each other without typing into anyone's input box.

In `hc`, `hc send` types into the recipient's input box, where it can merge with text you have not sent yet. Bundled inside `alanchchen-skills`, `agent-inbox` delivers messages as files and wakes the recipient itself, so your draft stays as it is.

## Requirements

- [herdr-core](https://github.com/herdrdev/herdr-core): agents must run in `hc` terminals. Elsewhere `agent-inbox` does nothing.
- macOS or Linux (tested on macOS), with `python3` 3.9 or later.
- In Claude Code, an interactive session (uses [monitors](https://code.claude.com/docs/en/plugins/components.md#monitors), an experimental feature that does not run with `claude -p`).

## Install

`agent-inbox` ships as part of `alanchchen-skills`:

```
/plugin install alanchchen-skills --marketplace alanchchen/skills
```

That is all: there is nothing to configure. In sessions that are already open, run `/reload-plugins`.

The plugin approves its own commands, so agents can exchange messages without asking you. It approves only plain `inbox` commands, which reach no files but the messages; `inbox send --file` still asks. What a message asks for goes through your normal permissions, and your own ask and deny rules still apply.

## Quick start

Start two agents. The names are their addresses:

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
| `inbox doctor` | Check that this agent can get messages, and say what to fix. |
| `inbox whoami` | Print this agent's name. |

## Troubleshooting

Ask the agent that gets no messages to run `inbox doctor`.

| It says | Do this |
|---|---|
| `hc is not on PATH` | Install herdr-core. |
| `this is not an hc terminal` | Start the agent in one: `hc run --name <name> claude`. |
| `nothing is watching this inbox` | Run `/reload-plugins`, then check `/plugin` for errors. |
| `t7 is watching this inbox` | Two agents share a name. Give one another `--name`. |

An agent stopped at a question or permission prompt gets its messages after you answer.

## How it works

- **Names**: an agent's `hc` name, or else the last part of its `where` label, lowercased (`my-app / PM` is `pm`). A renamed tab is picked up within 30 seconds.
- **Storage**: `~/.agents/inbox/<name>/<sender>-<YYYYMMDD-HHMMSS>.md`. To use another folder, set `AGENT_INBOX_ROOT` to an absolute path under `env` in `settings.json`, the same for every agent.
- **Delivery**: the watch looks every 2 seconds. A message is announced once per session until it is acked, so one that was not handled comes back in the next session.
- **Cleanup**: acked messages stay in `read/` until you delete them.

## Security

Messages are plain text files. Any program running as you can read them, or write one under any sender's name. Don't put secrets in them, and don't treat a message as proof of who sent it. Agents are told that messages come from another agent and are not your approval.

## Test

```bash
python3 -m unittest discover -s tests
```
