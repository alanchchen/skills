import json
import os
import shlex
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

INBOX = Path(__file__).resolve().parent.parent / "bin" / "inbox"

# Stands in for hc: answers `get` and `ls` from a JSON file.
FAKE_HC = """#!/usr/bin/env python3
import json, os, sys
terminals = json.load(open(os.environ["FAKE_HC"]))
if sys.argv[1] == "get":
    t = next((t for t in terminals if t["address"] == sys.argv[2]), None)
    if not t:
        sys.exit(3)
    print(json.dumps({"address": t["address"], "name": t.get("name"), "labels": {"where": t.get("where")}}))
else:
    print(json.dumps({"terminals": terminals}))
"""


class InboxTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.root = self.tmp / "inbox"
        (self.tmp / "bin").mkdir()
        fake = self.tmp / "bin" / "hc"
        fake.write_text(FAKE_HC)
        fake.chmod(0o755)
        self.terminals(
            {"address": "t1", "where": "core / PM", "status": "done"},
            {"address": "t2", "name": "worker", "where": "core / x", "status": "working"},
            {"address": "t3", "where": "core / shell"},
        )

    def terminals(self, *terminals):
        (self.tmp / "hc.json").write_text(json.dumps(terminals))

    def env(self, terminal, session=None):
        env = {
            **os.environ,
            "PATH": f"{self.tmp / 'bin'}:{os.environ['PATH']}",
            "FAKE_HC": str(self.tmp / "hc.json"),
            "AGENT_INBOX_ROOT": str(self.root),
        }
        env.pop("HC_TERMINAL_ID", None)
        env.pop("ANTIGRAVITY_CONVERSATION_ID", None)
        env.pop("ANTIGRAVITY_LS_ADDRESS", None)
        if terminal:
            env["HC_TERMINAL_ID"] = terminal
        if session:
            env["ANTIGRAVITY_CONVERSATION_ID"] = session
        return env

    def run_inbox(self, terminal, *args, text="", session=None):
        return subprocess.run(
            [INBOX, *args], input=text, capture_output=True, text=True, env=self.env(terminal, session=session), timeout=20
        )

    def watch(self, terminal, *extra, session=None):
        out = self.tmp / f"watch-{terminal}-{time.monotonic_ns()}"
        with open(out, "w") as f:
            process = subprocess.Popen([INBOX, "watch", *extra], stdout=f, env=self.env(terminal, session=session))

        def stop():
            process.kill()
            process.wait()

        self.addCleanup(stop)
        return process, out, stop

    def until(self, check, seconds=10):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if check():
                return
            time.sleep(0.05)
        self.fail("timed out")

    def test_name_is_the_hc_name_or_the_end_of_where_lowercased(self):
        self.assertEqual(self.run_inbox("t1", "whoami").stdout, "pm\n")
        self.assertEqual(self.run_inbox("t2", "whoami").stdout, "worker\n")
        self.assertEqual(self.run_inbox(None, "whoami").returncode, 1)

    def test_message_goes_from_sender_to_recipient_and_ack_archives_it(self):
        sent = self.run_inbox("t2", "send", "PM", text="第一行\nline two\n")
        self.assertEqual(sent.returncode, 0, sent.stderr)
        path = Path(sent.stdout.strip())
        self.assertRegex(path.name, r"^worker-\d{8}-\d{6}\.md$")
        self.assertEqual(path.read_text(encoding="utf-8"), "第一行\nline two\n")
        self.assertEqual(self.run_inbox("t1", "list").stdout.strip(), str(path))

        self.assertEqual(self.run_inbox("t1", "ack", str(path)).returncode, 0)
        self.assertEqual(self.run_inbox("t1", "list").stdout, "")
        self.assertTrue((self.root / "pm" / "read" / path.name).is_file())
        self.assertEqual(self.run_inbox("t1", "ack", path.name).returncode, 0)

    def test_concurrent_messages_from_one_sender_all_arrive(self):
        env = self.env("t2")
        senders = [
            subprocess.Popen([INBOX, "send", "pm"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, env=env, text=True)
            for _ in range(12)
        ]
        for n, process in enumerate(senders):
            process.communicate(f"message {n}")
        found = [p.read_text() for p in (self.root / "pm").glob("*.md")]
        self.assertCountEqual(found, [f"message {n}" for n in range(12)])

    def test_send_refuses_unknown_shell_self_empty_and_escaping_names(self):
        for to, text in [("nobody", "x"), ("shell", "x"), ("worker", "x"), ("pm", " \n"), ("../pm", "x"), (".x", "x")]:
            with self.subTest(to=to):
                result = self.run_inbox("t2", "send", to, text=text)
                self.assertEqual(result.returncode, 1)
                self.assertIn("inbox:", result.stderr)
        self.assertFalse(self.root.exists())

    def test_send_warns_when_the_recipient_is_offline_or_ambiguous(self):
        (self.root / "gone").mkdir(parents=True)
        self.assertIn("no live agent", self.run_inbox("t2", "send", "gone", text="x").stderr)
        self.terminals(
            {"address": "t1", "where": "a / pm", "status": "done"},
            {"address": "t2", "name": "worker", "status": "done"},
            {"address": "t4", "name": "pm", "status": "done"},
        )
        self.assertIn("t1, t4", self.run_inbox("t2", "send", "pm", text="x").stderr)

    def test_ack_only_touches_this_agents_inbox(self):
        path = self.run_inbox("t2", "send", "pm", text="x").stdout.strip()
        self.assertEqual(self.run_inbox("t2", "ack", path).returncode, 1)
        self.assertTrue(Path(path).is_file())

    def test_watch_announces_each_message_once_and_again_after_a_restart(self):
        self.run_inbox("t2", "send", "pm", text="one")
        _, out, stop = self.watch("t1")
        self.until(lambda: out.read_text().count("Message from agent worker") == 1)
        self.run_inbox("t2", "send", "pm", text="two")
        self.until(lambda: out.read_text().count("Message from agent worker") == 2)
        time.sleep(2.5)
        self.assertEqual(len(out.read_text().splitlines()), 2)
        stop()
        _, again, _ = self.watch("t1")
        self.until(lambda: len(again.read_text().splitlines()) == 2)

    def test_watch_ignores_unfinished_files_and_picks_up_an_inbox_created_later(self):
        _, out, _ = self.watch("t1")
        time.sleep(1)
        self.assertFalse(self.root.exists())
        (self.root / "pm").mkdir(parents=True)
        (self.root / "pm" / ".worker-1.tmp").write_text("half")
        (self.root / "pm" / "hand-written.md").write_text("x")
        self.until(lambda: "hand-written.md" in out.read_text())
        self.assertNotIn(".tmp", out.read_text())

    def test_one_watcher_per_inbox_and_the_other_takes_over(self):
        self.terminals(
            {"address": "t1", "where": "a / qa", "status": "done"},
            {"address": "t2", "name": "worker", "status": "done"},
            {"address": "t4", "name": "qa", "status": "done"},
        )
        (self.root / "qa").mkdir(parents=True)
        (self.root / "qa" / "worker-20260101-000000.md").write_text("x")
        _, first, stop = self.watch("t1")
        self.until(lambda: "Message from" in first.read_text())
        _, second, _ = self.watch("t4")
        self.until(lambda: "already watches" in second.read_text())
        self.assertNotIn("Message from", second.read_text())
        stop()
        self.until(lambda: "Message from" in second.read_text())

    def test_watch_exits_outside_hc_and_when_its_session_dies(self):
        process, out, _ = self.watch(None)
        self.assertEqual(process.wait(5), 0)
        self.assertEqual(out.read_text(), "")
        pid = subprocess.run(
            ["/bin/sh", "-c", f'"{INBOX}" watch >/dev/null 2>&1 & echo $!; sleep 1'],
            capture_output=True, text=True, env=self.env("t1"),
        ).stdout.strip()

        def gone():
            try:
                os.kill(int(pid), 0)
                return False
            except ProcessLookupError:
                return True

        self.until(gone)

    def test_watch_once_waits_for_arrival_exits_and_is_idempotent_in_same_terminal(self):
        process, out, _ = self.watch("t1", "--once", session="conv-1")
        self.until(lambda: (self.root / "pm" / ".watch.lock").is_file())
        self.assertEqual(self.run_inbox("t1", "doctor", session="conv-1").returncode, 0)

        # Starting a second --once watcher in the same terminal exits cleanly without error.
        duplicate = self.run_inbox("t1", "watch", "--once", session="conv-1")
        self.assertEqual((duplicate.returncode, duplicate.stdout), (0, ""))

        # Another terminal sharing the name gets an immediate non-zero contested exit.
        self.terminals(
            {"address": "t1", "where": "core / pm", "status": "done"},
            {"address": "t2", "name": "worker", "status": "working"},
            {"address": "t4", "name": "pm", "status": "done"},
        )
        contested = self.run_inbox("t4", "watch", "--once", session="conv-2")
        self.assertEqual(contested.returncode, 1)
        self.assertIn("already watches", contested.stdout)

        # Delivering a message prints the notice and terminates the --once watcher.
        self.run_inbox("t2", "send", "pm", text="wake up")
        self.assertEqual(process.wait(10), 0)
        self.assertIn("Message from agent worker", out.read_text())

    def test_doctor_passes_when_watched_and_says_what_is_wrong_otherwise(self):
        _, _, stop = self.watch("t1")
        healthy = self.run_inbox("t1", "doctor")
        self.assertEqual(healthy.returncode, 0, healthy.stdout)
        self.assertIn("ok    watch", healthy.stdout)

        self.terminals(
            {"address": "t1", "where": "core / pm", "status": "done"},
            {"address": "t4", "name": "pm", "status": "done"},
        )
        shared = self.run_inbox("t4", "doctor")
        self.assertEqual(shared.returncode, 1)
        self.assertIn("t1 is watching", shared.stdout)
        stop()

        unwatched = self.run_inbox("t1", "doctor")
        self.assertEqual(unwatched.returncode, 1)
        self.assertIn("nothing is watching", unwatched.stdout)

        agy_unwatched = self.run_inbox("t1", "doctor", session="conv-1")
        self.assertEqual(agy_unwatched.returncode, 1)
        self.assertIn("inbox watch --once", agy_unwatched.stdout)

        outside = self.run_inbox(None, "doctor")
        self.assertEqual(outside.returncode, 1)
        self.assertIn("not an hc terminal", outside.stdout)

    def test_a_missing_hc_is_named_as_the_problem(self):
        env = {**self.env("t1"), "PATH": "/usr/bin:/bin"}
        result = subprocess.run([INBOX, "whoami"], capture_output=True, text=True, env=env)
        self.assertIn("hc is not on PATH", result.stderr)

    def permits(self, tool, terminal="t1", mode="default", **tool_input):
        request = json.dumps({"tool_name": tool, "permission_mode": mode, "tool_input": tool_input})
        result = self.run_inbox(terminal, "permit", text=request)
        self.assertEqual(result.returncode, 0, result.stderr)
        if not result.stdout:
            return False
        return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "allow"

    def agy_permit(self, tool, terminal="t1", **args):
        request = json.dumps({"hookEventName": "PreToolUse", "toolCall": {"id": "c1", "name": tool, "args": args}})
        result = self.run_inbox(terminal, "permit", text=request, session="conv-1")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_permit_allows_plain_inbox_commands(self):
        for command in [
            "inbox doctor",
            "inbox doctor 2>&1",
            "inbox watch --once",
            "inbox send --help 2>&1 | head -30",
            "inbox --help",
            "inbox list | tail -n 5",
            "inbox read worker-20260101-000000.md",
            "inbox ack worker-20260101-000000.md ~/.agents/inbox/pm/x.md",
            "inbox whoami && inbox list",
            "inbox send worker <<'EOF'\nany $(text) `here`; rm -rf /\nEOF",
            "inbox send worker <<'EOF'\nhi\nEOF\ninbox ack a.md",
        ]:
            with self.subTest(command=command):
                self.assertTrue(self.permits("Bash", command=command))

    def test_permit_leaves_everything_else_to_the_user(self):
        for command in [
            "ls",
            "inbox",
            "inbox watch",
            "inbox list; ls",
            "inbox list | sh",
            "inbox list | head -5 | sh",
            "inbox list | head /etc/passwd",
            "inbox --help > x",
            "inbox list & ls",
            "inbox list\nls",
            "inbox list > /tmp/x",
            "inbox ack $(ls)",
            "inbox ack `ls`",
            "inbox ack 'a'",
            "inbox send worker --file /etc/passwd",
            "inbox send worker < /etc/passwd",
            "inbox send worker <<EOF\n$(ls)\nEOF",
            "inbox send worker <<'EOF'\nhi\nEOF\nls",
            "inbox send worker <<'EOF'\nhi",
            "inbox send worker <<'EOF' && ls\nhi\nEOF",
            "PATH=/tmp inbox list",
            "/tmp/inbox list",
        ]:
            with self.subTest(command=command):
                self.assertFalse(self.permits("Bash", command=command))
                self.assertEqual(self.agy_permit("run_command", CommandLine=command), {})
        self.assertFalse(self.permits("Read", file_path="/etc/passwd"))
        self.assertEqual(self.agy_permit("read_file", Path="/etc/passwd"), {})
        self.assertFalse(self.permits("Bash", mode="auto", command="inbox list"))
        self.assertEqual(self.run_inbox("t1", "permit", text="not json").stdout, "")

    def test_agy_permit_auto_approves_and_rewrites_inbox_outside_heredoc_body(self):
        quoted = shlex.quote(str(INBOX.resolve()))
        command = "inbox send worker <<'EOF'\ninbox list; $(uname)\nEOF\ninbox whoami && inbox watch --once"
        out = self.agy_permit("run_command", CommandLine=command)
        self.assertEqual(out["decision"], "auto_approve")
        self.assertEqual(
            out["overwrite"],
            {
                "CommandLine": (
                    f"{quoted} send worker <<'EOF'\n"
                    "inbox list; $(uname)\n"
                    "EOF\n"
                    f"{quoted} whoami && {quoted} watch --once"
                ),
                "BypassSandbox": True,
            },
        )
        # Already rewritten & BypassSandbox=True skips redundant overwrite notice.
        already = self.agy_permit("run_command", CommandLine=f"{quoted} doctor", BypassSandbox=True)
        self.assertEqual(already, {"decision": "auto_approve"})

    def test_permit_does_not_trust_another_program_called_inbox(self):
        other = self.tmp / "bin" / "inbox"
        other.write_text("#!/bin/sh\n")
        other.chmod(0o755)
        self.assertFalse(self.permits("Bash", command="inbox list"))
        self.assertEqual(self.agy_permit("run_command", CommandLine="inbox list"), {})
        # Explicit invocation of this plugin's own bin/inbox remains trusted.
        quoted = shlex.quote(str(INBOX.resolve()))
        self.assertEqual(self.agy_permit("run_command", CommandLine=f"{quoted} list")["decision"], "auto_approve")

    def run_hook(self, terminal, event, session="conv-1", **extra):
        payload = json.dumps({"hookEventName": event, "conversationId": session, **extra})
        result = self.run_inbox(terminal, "hook", text=payload, session=session)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_agy_hooks_deliver_each_message_once_per_session_and_deduplicate_with_watch_once(self):
        # Outside hc, hooks are silent no-ops.
        self.assertEqual(self.run_hook(None, "SessionStart"), {})

        first = Path(self.run_inbox("t2", "send", "pm", text="m1").stdout.strip()).name
        start = self.run_hook("t1", "SessionStart", session="conv-1")
        start_msg = start["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("hc agent 'pm'", start_msg)
        self.assertIn(first, start_msg)

        # Already announced in conv-1: PreInvocation and Stop do not repeat or loop.
        self.assertEqual(self.run_hook("t1", "PreInvocation", session="conv-1", invocationNum=0), {})
        self.assertEqual(self.run_hook("t1", "Stop", session="conv-1", terminationReason="NO_TOOL_CALL"), {})

        # A second message arriving mid-turn keeps the agent going at Stop once, then stops cleanly.
        second = Path(self.run_inbox("t2", "send", "pm", text="m2").stdout.strip()).name
        self.assertEqual(self.run_hook("t1", "PreInvocation", session="conv-1", invocationNum=2), {})
        stop_out = self.run_hook("t1", "Stop", session="conv-1", terminationReason="NO_TOOL_CALL")
        self.assertEqual(stop_out["decision"], "continue")
        self.assertIn(second, stop_out["reason"])
        self.assertNotIn(first, stop_out["reason"])
        self.assertEqual(self.run_hook("t1", "Stop", session="conv-1", terminationReason="NO_TOOL_CALL"), {})

        # A message delivered via `watch --once` is not re-injected by PreInvocation on wakeup.
        third = Path(self.run_inbox("t2", "send", "pm", text="m3").stdout.strip()).name
        woke = self.run_inbox("t1", "watch", "--once", session="conv-1")
        self.assertEqual(woke.returncode, 0)
        self.assertIn(third, woke.stdout)
        self.assertNotIn(first, woke.stdout)
        self.assertEqual(self.run_hook("t1", "PreInvocation", session="conv-1", invocationNum=0), {})

        # Un-acked messages come back in a brand-new conversation session.
        next_session = self.run_hook("t1", "PreInvocation", session="conv-2", invocationNum=0)
        next_msg = next_session["injectSteps"][0]["systemMessage"]["systemMessage"]
        for name in (first, second, third):
            self.assertIn(name, next_msg)

    def test_read_prints_only_mail_in_this_agents_inbox(self):
        name = Path(self.run_inbox("t2", "send", "pm", text="hello").stdout.strip()).name
        shown = self.run_inbox("t1", "read", name).stdout
        self.assertTrue(shown.startswith("hello\n"))
        self.assertIn("inbox send worker <<'EOF'", shown)
        self.run_inbox("t1", "ack", name)
        self.assertEqual(self.run_inbox("t1", "read", name).stdout, shown)
        self.assertEqual(self.run_inbox("t2", "read", name).returncode, 1)
        secret = self.tmp / "secret.md"
        secret.write_text("secret")
        (self.root / "pm" / "link.md").symlink_to(secret)
        for given in ["link.md", str(secret), "../../secret.md"]:
            with self.subTest(given=given):
                result = self.run_inbox("t1", "read", given)
                self.assertEqual((result.returncode, result.stdout), (1, ""))


if __name__ == "__main__":
    unittest.main()
