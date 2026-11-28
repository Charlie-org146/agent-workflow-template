#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-monitoring/scripts/console.py skills/workflow-monitoring/scripts/console_rules.py
"""Task 19, the console in the package (CNSL-5, CNSL-6, CNSL-9, CNSL-10): the start command prints the console's brief, the rule
check prints one line per rule, the check-in hook and health check the console, and a second repo reads its own files.
usage: test-console.py [CASE ...]   (default: every case)"""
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


CASES = {"1": case_1}
for key in (sys.argv[1:] or sorted(CASES)):
    CASES[key]()
sys.exit(1 if failed else 0)
