#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-monitoring/scripts/console.py skills/workflow-monitoring/scripts/console_rules.py
"""Task 19, the console in the package (CNSL-5, CNSL-6, CNSL-9, CNSL-10): the start command prints the console's brief, the rule
check prints one line per rule, the check-in hook and health check the console, and a second repo reads its own files.
usage: test-console.py [CASE ...]   (default: every case)"""
import datetime
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "..", "skills", "workflow-monitoring", "scripts")
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def make_repo(tmp, name, lists=None):
    """A git repo with a console set: its lists file at .loop/<name>-console/console.json."""
    root = os.path.join(tmp, name)
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    os.makedirs(os.path.join(root, ".loop"))
    place = ".loop/%s-console" % name
    cfg = {"base": "main", "console": {"file": place + "/console.json"}}
    json.dump(cfg, open(os.path.join(root, ".loop", "config.json"), "w"))
    os.makedirs(os.path.join(root, place))
    lists = lists or {"s1_paused": {}, "task_goals": [], "timer_log": place + "/timer-log.txt",
                      "records": place + "/records.md", "rules": place + "/rules.md"}
    json.dump(lists, open(os.path.join(root, place, "console.json"), "w"))
    subprocess.run(["git", "-C", root, "add", "-A"], check=True)
    subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init"], check=True)
    return root


def iso(minutes_ago=0):
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp(minutes_ago=0):
    return (datetime.datetime.now() - datetime.timedelta(minutes=minutes_ago)).strftime("%Y-%m-%d %H:%M")


def write_run(root, slug, status, step, log):
    runs = os.path.join(root, ".git", "loop", "runs")
    os.makedirs(runs, exist_ok=True)
    json.dump({"slug": slug, "status": status, "step": step, "updated": log[-1].split(" ")[0] if log else iso(), "log": log},
              open(os.path.join(runs, slug + ".json"), "w"))


def fake_bin(tmp):
    """gh answers pr list and run list from $FAKE_PRS / $FAKE_RUNS (JSON files); claude and codex log any call and fail."""
    bin_dir = os.path.join(tmp, "fakebin")
    os.makedirs(bin_dir)
    scripts = {"gh": 'case "$1 $2" in "pr list") cat "${FAKE_PRS:-/dev/null}" 2>/dev/null || echo "[]";; "run list") cat "${FAKE_RUNS:-/dev/null}" 2>/dev/null || echo "[]";; *) echo "[]";; esac\n',
               "claude": 'echo "$0 $*" >> "$FAKE_CALLS"; exit 1\n', "codex": 'echo "$0 $*" >> "$FAKE_CALLS"; exit 1\n'}
    for name, body in scripts.items():
        path = os.path.join(bin_dir, name)
        open(path, "w").write("#!/bin/sh\n" + body)
        os.chmod(path, 0o755)
    return bin_dir


def snapshot_of(root):
    """Every file under the repo (the work tree and .git) with its size and mtime, and the ref list: a write shows."""
    files = []
    for base, _, names in os.walk(root):
        for name in names:
            path = os.path.join(base, name)
            stat = os.stat(path)
            files.append((os.path.relpath(path, root), stat.st_size, stat.st_mtime_ns))
    refs = subprocess.run(["git", "-C", root, "for-each-ref"], capture_output=True, text=True).stdout
    return sorted(files), refs


def clean_repo(tmp, name="alpha"):
    """A console repo whose six rules all pass: a paused branch at its head, a fresh running goal, a clean gate-check log."""
    root = make_repo(tmp, name)
    git = lambda *a: subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), capture_output=True, text=True).stdout.strip()
    git("branch", "loop/paused-a")
    place = ".loop/%s-console" % name
    lists = {"s1_paused": {"loop/paused-a": git("rev-parse", "--short=9", "loop/paused-a")}, "task_goals": ["g-run", "g-queued"],
             "timer_log": place + "/timer-log.txt", "records": place + "/records.md", "rules": place + "/rules.md"}
    json.dump(lists, open(os.path.join(root, place, "console.json"), "w"))
    write_run(root, "g-run", "running", "plan", [iso(15) + " start", iso(5) + " plan"])
    write_run(root, "g-queued", "queued", "idea", [iso(2) + " start"])
    write_run(root, "g-old", "done", "done", [iso(600) + " start", iso(590) + " plan"])
    open(os.path.join(root, place, "timer-log.txt"), "w").write("%s gate check: clean\n" % stamp(5))
    subprocess.run(["git", "-C", root, "add", "-A"], check=True)
    subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "console"], check=True)
    git("branch", "-f", "loop/paused-a", "HEAD")  # the recorded head is the one the list names
    lists["s1_paused"]["loop/paused-a"] = git("rev-parse", "--short=9", "loop/paused-a")
    json.dump(lists, open(os.path.join(root, place, "console.json"), "w"))
    subprocess.run(["git", "-C", root, "add", "-A"], check=True)
    subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "heads"], check=True)
    return root


def rules(root, tmp, **extra):
    """console.py rules in the repo with the fakes on PATH; returns (code, output, calls the fake agents saw)."""
    calls = os.path.join(tmp, "calls.log")
    env = dict(os.environ, LOOP_ROLE="worker", HOME=tmp, USERPROFILE=tmp, PATH=fake_bin_path(tmp), FAKE_CALLS=calls)
    env.update(extra)
    done = subprocess.run([sys.executable, os.path.join(SCRIPTS, "console.py"), "rules"], cwd=root, env=env, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr, (open(calls).read() if os.path.exists(calls) else "")


def fake_bin_path(tmp):
    bin_dir = os.path.join(tmp, "fakebin")
    return bin_dir + os.pathsep + "/usr/bin:/bin"


def console(root, *args):
    env = dict(os.environ, LOOP_ROLE="worker", HOME=os.path.dirname(root), USERPROFILE=os.path.dirname(root))
    done = subprocess.run([sys.executable, os.path.join(SCRIPTS, "console.py")] + list(args), cwd=root, env=env,
                          capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def case_1():
    """Done line 1: start prints the brief: rules page with both lists, the four routines with schedules, the places."""
    with tempfile.TemporaryDirectory() as tmp:
        root = make_repo(tmp, "alpha")
        code, out = console(root, "start")
        check(code == 0 and "Rules page" in out and "Standing today" in out and "Printed rules" in out,
              "start prints the rules page with both lists")
        routines = ("gate check", "red team", "status nudge", "check-in")
        check(all(r in out.lower() for r in routines) and out.count("cron ") >= 4, "start prints the four routines each with its schedule")
        places = [".loop/alpha-console/records.md", ".loop/alpha-console/rules.md", ".loop/alpha-console/timer-log.txt"]
        check(all(p in out for p in places), "start names the places of the records, the rules and the timer log in that repo")
        check("/Users" not in out and tmp not in out, "start prints no absolute path")


def case_2():
    """Done line 2: the rule check prints one line each for S1 S2 P1 P2 P3 T2, reads only this repo, makes no model call, writes nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        fake_bin(tmp)
        root = clean_repo(tmp)
        before = snapshot_of(root)
        code, out, calls = rules(root, tmp)
        lines = [l for l in out.splitlines() if l.strip()]
        check(code == 0 and [l.split(" ")[0] for l in lines] == ["S1", "S2", "P1", "P2", "P3", "T2"], "rules prints one line each for S1, S2, P1, P2, P3 and T2, in that order")
        check(len(lines) == 6 and all(l.split(" ")[1] == "\u2713" for l in lines), "a clean repo shows a tick on every line")
        check(any(ch.isdigit() for ch in lines[1]) if len(lines) == 6 else False, "a line carries its number")
        check(calls == "", "the rule check makes no model call")
        check(snapshot_of(root) == before, "the rule check writes nothing: work tree, .git and refs are unchanged")


CASES = {"1": case_1, "2": case_2}
for key in (sys.argv[1:] or sorted(CASES)):
    CASES[key]()
sys.exit(1 if failed else 0)
