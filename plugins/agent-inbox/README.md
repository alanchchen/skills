# agent-inbox

File inboxes for Claude Code agents running in [herdr-core](https://github.com/herdrdev/herdr-core) (`hc`) terminals.

`hc send` types into the recipient's input box, where it can merge with text a person has not sent yet. This plugin delivers through files instead: a plugin monitor watches the inbox from session start and wakes the agent when a message arrives.

```
/plugin install agent-inbox --marketplace alanchchen/skills
```

| Command | What it does |
|---|---|
| `inbox send <name>` | Send stdin, or `--file <path>`. Fails when the recipient does not exist. |
| `inbox list` | List messages not acked yet. |
| `inbox ack <file>...` | Mark messages handled, moving them to `read/`. |
| `inbox whoami` | Print this agent's name. |
| `inbox watch` | Print pending messages as they arrive. The monitor runs this. |

## How it works

- **Names**: an agent's `hc` name, or else the last part of its `where` label, lowercased (`my-app / PM` is `pm`). A renamed tab is picked up within 30 seconds.
- **Storage**: `~/.agents/inbox/<name>/<sender>-<YYYYMMDD-HHMMSS>.md`, or under `$AGENT_INBOX_ROOT`. Agents that write these files by hand interoperate.
- **Delivery**: a message is announced once per session until it is acked, so one that was not handled comes back in the next session.
- **One watcher per inbox**: when two sessions share a name, the first keeps the inbox and the other is told.
- Outside an `hc` terminal the monitor exits at once. It never creates an inbox; `inbox send` does.

Needs `python3` and Claude Code with plugin monitors, an experimental feature. Monitors do not run with `claude -p`.

## Test

```bash
python3 -m unittest discover -s plugins/agent-inbox/tests
```
