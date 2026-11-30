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
import time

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
env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, PATH=bin_dir + os.pathsep + os.environ["PATH"])


def run():
    done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home], capture_output=True, text=True, env=env)
    return done, [json.loads(x) for x in done.stdout.splitlines() if x.startswith("{")]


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
import ast
tree = ast.parse(source)
imports = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
calls = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "") for n in ast.walk(tree) if isinstance(n, ast.Call)}
check(imports <= {"argparse", "datetime", "fcntl", "hashlib", "json", "os", "re", "stat", "sys", "time"} and not calls & {"system", "popen", "fork", "forkpty", "startfile", "eval", "exec", "compile", "__import__", "import_module"} and not {c for c in calls if c.startswith(("exec", "spawn", "posix_spawn"))},
      "the script imports only an allow list and calls no process, eval or import function")
check(by["s1"]["first"] is True and [r["first"] for r in rows if r["session"] == "s1"] == [False], "the first reading of a session says first, a later one does not")
with open(os.path.join(proj, "s3.jsonl"), "w") as handle:
    handle.write(turn("e", 7).replace('"cwd"', '"isSidechain": true, "cwd"') + turn("f", 3))
done, rows = run()
three = [r for r in rows if r["session"] == "s3"][0]
check(three["tokens"] == (100 + 7) + (100 + 3), "a subagent line's tokens count once")
with open(os.path.join(proj, "s1.jsonl"), "w") as handle:
    handle.write(turn("z", 1))  # rewritten and shorter
done, rows = run()
check([r["tokens"] for r in rows if r["session"] == "s1"] == [101], "a rewritten transcript starts again, never a negative figure")
check("/x/.git" not in saved and "proj" not in saved and "worktrees" not in saved, "no path from the transcript is saved")
lock_proc = subprocess.Popen([sys.executable, "-c", "import fcntl,sys;f=open(%r,'w');fcntl.flock(f,fcntl.LOCK_EX);print('ready',flush=True);sys.stdin.read()" % os.path.join(home, "session-readings.lock")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
lock_proc.stdout.readline()
before = open(os.path.join(home, "session-readings.jsonl")).read()
done, rows = run()
check("skipped" in done.stdout and not rows and open(os.path.join(home, "session-readings.jsonl")).read() == before, "a second reading while one runs is skipped and appends nothing")
lock_proc.stdin.close()
lock_proc.wait()
# round two: window, corrupt middle line, error path, weekly_reset, dry run, sidechain-only, governor
old = os.path.join(proj, "old.jsonl")
with open(old, "w") as handle:
    handle.write(turn("o", 1))
os.utime(old, (time.time() - 3 * 86400, time.time() - 3 * 86400))
done, rows = run()
check("old" not in [r["session"] for r in rows], "a transcript older than the 24-hour window gets no reading")
with open(os.path.join(proj, "s4.jsonl"), "w") as handle:
    handle.write(turn("g1", 5) + "{not json " + SECRET + "\n" + turn("g2", 6))
done, rows = run()
four = [r for r in rows if r["session"] == "s4"][0]
check(four["tokens"] == (100 + 5) + (100 + 6) and done.returncode == 0, "a corrupt middle line is skipped, the others still count")
check(SECRET not in done.stdout + done.stderr + open(os.path.join(home, "session-readings.jsonl")).read() + open(os.path.join(home, "session-readings.state.json")).read(), "after every run no output, error or saved file holds the private string")
with open(os.path.join(proj, "s5.jsonl"), "w") as handle:
    handle.write(turn("h", 4).replace('"cwd"', '"isSidechain": true, "cwd"'))
done, rows = run()
five = [r for r in rows if r["session"] == "s5"][0]
check(five["model"] is None and five["model_source"] == "none" and five["context"] is None and five["context_source"] == "none" and five["tokens"] == 104,
      "only subagent lines: model and context are null with source none, never report")
saved_before = open(os.path.join(home, "session-readings.jsonl")).read()
with open(os.path.join(proj, "s6.jsonl"), "w") as handle:
    handle.write(turn("i", 0, usage=False).replace("/x/.git/loop/worktrees/g", "/somewhere/else"))
done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home, "--weekly-pct", "3.5", "--weekly-reset", "2026-12-02T01:00:00Z", "--dry-run"], capture_output=True, text=True, env=env)
six = [json.loads(x) for x in done.stdout.splitlines() if x.startswith("{")]
six = [r for r in six if r["session"] == "s6"][0]
check(six["weekly_reset"] == "2026-12-02T01:00:00Z" and six["weekly_pct"] == 3.5 and six["role"] == "governor", "an estimate row carries weekly_pct, weekly_reset as ISO UTC, and a governor role")
check(saved_before == open(os.path.join(home, "session-readings.jsonl")).read() and "s6" not in saved_before, "a dry run saves nothing")
done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home, "--weekly-reset", "soon", "--dry-run"], capture_output=True, text=True, env=env)
check(all(json.loads(x).get("weekly_reset") is None for x in done.stdout.splitlines() if x.startswith("{")), "a weekly_reset that is not a time is saved as null")
# review round: hostile input must not stop the other sessions
hostile = os.path.join(proj, "hostile.jsonl")
with open(hostile, "w") as handle:
    handle.write('{"type":"assistant","requestId":[1],"message":{"usage":{"input_tokens":5}}}\n{"type":"assistant","requestId":{"a":1},"message":{"usage":{"input_tokens":-9,"output_tokens":true}}}\n')
    handle.write('{"type":"assistant","message":{"model":"<synthetic>","usage":{"input_tokens":0}}}\n')
with open(os.path.join(proj, "deep.jsonl"), "w") as handle:
    handle.write("[" * 200000 + "\n")
with open(os.path.join(proj, "evil name\"x.jsonl"), "w") as handle:
    handle.write(turn("k", 1))
os.mkfifo(os.path.join(proj, "pipe.jsonl"))
done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home, "--weekly-pct", "nan", "--dry-run"], capture_output=True, text=True, env=env, timeout=30)
rows = [json.loads(x) for x in done.stdout.splitlines() if x.startswith("{")]
names = [r["session"] for r in rows]
check(done.returncode == 0 and "Traceback" not in done.stderr and "hostile" in names and "deep" in names, "a hostile line, a deeply nested line and a named pipe do not stop the reading")
hostile_row = [r for r in rows if r["session"] == "hostile"][0]
check(hostile_row["tokens"] == 5 and hostile_row["model"] is None and hostile_row["context"] == 0, "a list key, a negative figure, a boolean and a synthetic line are never misread")
check("pipe" not in names and not any(" " in n or '"' in n for n in names) and any(n.startswith("name-") for n in names), "a named pipe is skipped and a stray file name is saved only as a hash")
check(all(r.get("weekly_pct") is None for r in rows), "a weekly-pct that is not a number is saved as null")
# review round 2: a subagent file, the same file name in two folders, private files
sub = os.path.join(proj, "sess9", "subagents")
os.makedirs(sub)
with open(os.path.join(sub, "agent-1.jsonl"), "w") as handle:
    handle.write(turn("u", 3).replace('"cwd"', '"isSidechain": true, "cwd"'))
other = os.path.join(tmp, "proj", "q")
os.makedirs(other)
with open(os.path.join(other, "s1.jsonl"), "w") as handle:
    handle.write(turn("v", 2))
done, rows = run()
agent = [r for r in rows if r["session"] == "agent-1"][0]
check(agent["kind"] == "subagent" and agent["parent"] == "sess9" and agent["tokens"] == 103, "a subagent file is a row of kind subagent that names its parent session")
twice = [r for r in rows if r["session"] == "s1"]
check(len(twice) == 2 and sorted(r["tokens"] for r in twice) == [0, 102], "the same file name in two folders keeps two separate totals (the old one has nothing new, the other starts first)")
check(all(r["kind"] in ("session", "subagent") for r in rows) and oct(os.stat(os.path.join(home, "session-readings.jsonl")).st_mode & 0o777) == "0o600", "every row has a kind and the saved files are private (0600)")
done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home, "--hours", "nan", "--weekly-pct", "250", "--dry-run"], capture_output=True, text=True, env=env)
check(done.returncode == 0 and all(r.get("weekly_pct") is None for r in (json.loads(x) for x in done.stdout.splitlines() if x.startswith("{"))), "a bad --hours or an out-of-range --weekly-pct is ignored, never fatal")
# review round 3: no raw file name in the state file; the process-start ban catches a variant
state_text = open(os.path.join(home, "session-readings.state.json")).read()
check('evil name' not in state_text and "evil" not in state_text and "name-" in state_text, "the state file holds no raw file name, only a hash of an odd one")
variant = ast.parse("import os\nos.execl('x')\nos.spawnvp(0, 'x', [])\nos.posix_spawnp('x', [], {})\nos.fork()")
variant_calls = {n.func.attr for n in ast.walk(variant) if isinstance(n, ast.Call)}
check(all(c in {"fork"} or c.startswith(("exec", "spawn", "posix_spawn")) for c in variant_calls), "the ban list matches execl, spawnvp, posix_spawnp and fork")
check("hasattr(os, \"fchmod\")" in source, "fchmod is only called where it exists")
# round 4: the weekly figures name their source and scope; absurd counts are dropped
done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home, "--weekly-pct", "3.5", "--dry-run"], capture_output=True, text=True, env=env)
estimates = [json.loads(x) for x in done.stdout.splitlines() if x.startswith("{") and '"tokens_source": "estimate"' in x]
check(estimates and all(r["weekly_source"] == "caller" and r["weekly_scope"] == "account" for r in estimates), "an estimate row says its weekly figures are the caller's and the account's")
with open(os.path.join(proj, "s7.jsonl"), "w") as handle:
    handle.write('{"type":"assistant","requestId":"big","message":{"usage":{"input_tokens":' + "9" * 20 + ',"output_tokens":7}}}\n')
done = subprocess.run([sys.executable, script, "--projects", os.path.join(tmp, "proj"), "--home", home, "--dry-run"], capture_output=True, text=True, env=env)
seven = [json.loads(x) for x in done.stdout.splitlines() if x.startswith("{") and '"session": "s7"' in x]
check(done.returncode == 0 and seven and seven[0]["tokens"] == 7, "a huge number in a usage line is dropped and does not stop the reading")
sys.exit(1 if fails else 0)
