#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-monitoring/scripts/session_reading.py
"""session-reading (task 24 goal 1): the 15-minute reader saves model, effort, context and tokens with a source for each,
marks a session with no usage report as an estimate, never keeps transcript text, and is a script (no model call)."""
import json
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
script = os.path.join(root, "skills", "workflow-monitoring", "scripts", "session_reading.py")
fails = 0
SECRET = "PRIVATE-STRING-7731"


def check(ok, name):
    global fails
    print(("PASS: " if ok else "FAIL: ") + name)
    fails += 0 if ok else 1


def turn(rid, out, text=SECRET, usage=True):
    line = {"type": "assistant", "requestId": rid, "effort": "low", "cwd": "/x/.git/loop/worktrees/g",
            "message": {"model": "claude-sonnet-5-5", "content": [{"type": "text", "text": text}]}}
    if usage:
        line["message"]["usage"] = {"input_tokens": 2, "cache_creation_input_tokens": 8, "cache_read_input_tokens": 90, "output_tokens": out}
    return json.dumps(line) + "\n"


tmp = tempfile.mkdtemp()
home, proj = os.path.join(tmp, "home"), os.path.join(tmp, "proj", "p")
os.makedirs(proj)
bin_dir = os.path.join(tmp, "bin")
os.makedirs(bin_dir)
for stub in ("claude", "codex"):
    with open(os.path.join(bin_dir, stub), "w") as handle:
        handle.write("#!/bin/sh\ntouch %s/CALLED\nexit 1\n" % tmp)
    os.chmod(os.path.join(bin_dir, stub), 0o755)
env = dict(os.environ, HOME=tmp, PATH=bin_dir + os.pathsep + os.environ["PATH"])


def run():
    done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home], capture_output=True, text=True, env=env)
    return done, [json.loads(x) for x in done.stdout.splitlines()]


with open(os.path.join(proj, "s1.jsonl"), "w") as handle:
    handle.write(turn("a", 10) + turn("a", 10) + turn("b", 20))  # a is written twice: counted once
with open(os.path.join(proj, "s2.jsonl"), "w") as handle:
    handle.write(turn("c", 0, usage=False))
done, rows = run()
by = {r["session"]: r for r in rows}
one = by.get("s1", {})
check(one.get("model") == "claude-sonnet-5-5" and one.get("effort") == "low" and one.get("context") == 100, "a session's model, effort and context size are saved")
check(one.get("tokens") == (100 + 10) + (100 + 20) and one.get("tokens_source") == "report" and one.get("model_source") == "report", "tokens count each response once, source report")
check(one.get("role") == "worker", "a session in a loop worktree is a worker")
check(by.get("s2", {}).get("tokens") is None and by["s2"]["tokens_source"] == "estimate" and by["s2"]["context_source"] == "estimate", "no usage report: marked estimate, never measured")
with open(os.path.join(proj, "s1.jsonl"), "a") as handle:
    handle.write(turn("d", 5) + '{"type": "assist')  # a half-written last line is left alone
done, rows = run()
check([r["tokens"] for r in rows if r["session"] == "s1"] == [105], "the second reading holds only tokens since the first")
saved = open(os.path.join(home, "session-readings.jsonl")).read() + open(os.path.join(home, "session-readings.state.json")).read()
check(SECRET not in saved and SECRET not in done.stdout + done.stderr, "no transcript text is saved or printed")
check(not os.path.exists(os.path.join(tmp, "CALLED")), "no model command was started")
source = open(script).read()
check(not any(word in source for word in ("subprocess", "urllib", "socket", "anthropic", "os.system", "http")), "the script imports no process, network or model code")
sys.exit(1 if fails else 0)
