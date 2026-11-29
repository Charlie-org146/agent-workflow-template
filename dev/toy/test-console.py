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
sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "workflow-delivery", "scripts"))
import private  # noqa: E402  (its HOME_DIR is the scan's own home-path rule)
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
    scripts = {"gh": '[ -z "$FAKE_GH_FAIL" ] || exit 1\ncase "$1 $2" in "pr list") if [ -f "$FAKE_PRS" ]; then cat "$FAKE_PRS"; else echo "[]"; fi;; "run list") if [ -f "$FAKE_RUNS" ]; then cat "$FAKE_RUNS"; else echo "[]"; fi;; *) echo "[]";; esac\n',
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
        check(private.HOME_DIR.search(out) is None and tmp not in out, "start prints no absolute path")
        json.dump({"timer_log": ".loop/alpha-console/timer-log.txt"}, open(os.path.join(root, ".loop/alpha-console/console.json"), "w"))
        code, out = console(root, "start")
        check(code == 0 and "None" not in out, "a lists file with only some keys still prints real places, never None")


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
        check(code == 0 and calls == "", "the rule check runs, and makes no model call")
        check(code == 0 and snapshot_of(root) == before, "the rule check runs, and writes nothing: work tree, .git and refs are unchanged")


def mark_of(out, rule):
    for line in out.splitlines():
        if line.startswith(rule + " "):
            return line.split(" ")[1], line
    return None, ""


def case_3():
    """Done lines 2 and 3: each rule turns to a cross on its own breakage and names the goal; an unreadable source prints ?."""
    with tempfile.TemporaryDirectory() as tmp:
        fake_bin(tmp)
        root = clean_repo(tmp)
        git = lambda *a: subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), capture_output=True, text=True).stdout.strip()
        # S1: a paused head moved
        git("checkout", "-q", "loop/paused-a")
        git("commit", "-q", "--allow-empty", "-m", "moved")
        git("checkout", "-q", "main")
        mark, line = mark_of(rules(root, tmp)[1], "S1")
        check(mark == "\u2717" and "loop/paused-a" in line, "S1 turns to a cross and names a paused goal that moved")
        git("branch", "-f", "loop/paused-a", json.load(open(os.path.join(root, ".loop/alpha-console/console.json")))["s1_paused"]["loop/paused-a"])
        check(mark_of(rules(root, tmp)[1], "S1")[0] == "\u2713", "S1 is a tick again with the head back")
        # S2: a ready goal waits longer than ready_wait
        write_run(root, "g-queued", "queued", "idea", [iso(20) + " start"])
        mark, line = mark_of(rules(root, tmp)[1], "S2")
        check(mark == "\u2717" and "g-queued" in line, "S2 names a ready goal idle past the wait")
        write_run(root, "g-queued", "queued", "idea", [iso(2) + " start"])
        check(mark_of(rules(root, tmp)[1], "S2")[0] == "\u2713", "S2 is a tick just inside the wait")
        # P1: no commit, step or report longer than silent_minutes (done line 3)
        write_run(root, "g-run", "running", "plan", [iso(60) + " start", iso(40) + " plan"])
        mark, line = mark_of(rules(root, tmp)[1], "P1")
        check(mark == "\u2717" and "g-run" in line, "P1 names a goal silent for longer than the setting")
        write_run(root, "g-run", "running", "plan", [iso(30) + " start", iso(25) + " plan"])
        check(mark_of(rules(root, tmp)[1], "P1")[0] == "\u2713", "P1 is a tick at 25 minutes")
        # P2: a step past late_factor times its usual time (done line 3); usual is 10 minutes from the done goal
        write_run(root, "g-run", "running", "plan", [iso(40) + " start", iso(25) + " plan"])
        mark, line = mark_of(rules(root, tmp)[1], "P2")
        check(mark == "\u2717" and "g-run" in line, "P2 names a step past twice its usual time")
        write_run(root, "g-run", "running", "plan", [iso(12) + " start", iso(5) + " plan"])
        check(mark_of(rules(root, tmp)[1], "P2")[0] == "\u2713", "P2 is a tick inside twice the usual time")
        os.remove(os.path.join(root, ".git", "loop", "runs", "g-old.json"))
        check(mark_of(rules(root, tmp)[1], "P2")[0] == "?", "P2 prints ? when no finished goal gives a usual time")
        write_run(root, "g-old", "done", "done", [iso(600) + " start", iso(590) + " plan"])
        # P3: a green pull request not merged within merge_within
        prs, runs = os.path.join(tmp, "prs.json"), os.path.join(tmp, "runs.json")
        json.dump([{"number": 7, "headRefName": "loop/g-run", "headRefOid": "abc"}], open(prs, "w"))
        json.dump([{"conclusion": "success", "status": "completed", "updatedAt": iso(30), "headSha": "abc"}], open(runs, "w"))
        mark, line = mark_of(rules(root, tmp, FAKE_PRS=prs, FAKE_RUNS=runs)[1], "P3")
        check(mark == "\u2717" and "7" in line, "P3 names a green pull request not merged in time")
        json.dump([{"conclusion": "success", "status": "completed", "updatedAt": iso(5), "headSha": "abc"}], open(runs, "w"))
        check(mark_of(rules(root, tmp, FAKE_PRS=prs, FAKE_RUNS=runs)[1], "P3")[0] == "\u2713", "P3 is a tick for a green run just now")
        # T2: a gate check in the last hour that was not one clean line
        log = os.path.join(root, ".loop/alpha-console/timer-log.txt")
        open(log, "w").write("%s gate check: clean\n%s gate check: a paused head moved, told the operation\n" % (stamp(20), stamp(10)))
        check(mark_of(rules(root, tmp)[1], "T2")[0] == "\u2717", "T2 turns to a cross when a gate check was not one clean line")
        # ?: an unreadable run record is never a tick
        open(os.path.join(root, ".git", "loop", "runs", "g-run.json"), "w").write("{broken")
        out = rules(root, tmp)[1]
        check(mark_of(out, "S2")[0] == "?" and mark_of(out, "P1")[0] == "?", "an unreadable run record prints ? on S2 and P1, never a tick")
        json.dump({"slug": "g-run", "status": "running", "step": "plan", "log": 5}, open(os.path.join(root, ".git", "loop", "runs", "g-run.json"), "w"))
        out = rules(root, tmp)[1]
        check(len(out.splitlines()) == 6 and all(mark_of(out, r)[0] == "?" for r in ("S1", "S2", "P1", "P2", "P3", "T2")),
              "a malformed run record gives six ? lines, not a crash")
        write_run(root, "g-run", "running", "plan", [iso(15) + " start", iso(5) + " plan"])
        check(mark_of(rules(root, tmp, FAKE_GH_FAIL="1")[1], "P3")[0] == "?", "GitHub failing prints ? on P3, never a tick")


def hook(root, text):
    """reply_hook.py check on a reply, run in the repo; returns the output."""
    path = os.path.join(os.path.dirname(root), "reply.txt")
    open(path, "w").write(text)
    env = dict(os.environ, LOOP_ROLE="worker", HOME=os.path.dirname(root), USERPROFILE=os.path.dirname(root))
    done = subprocess.run([sys.executable, os.path.join(SCRIPTS, "reply_hook.py"), "check", path], cwd=root, env=env, capture_output=True, text=True)
    return done.stdout + done.stderr


def reply_text(rule_lines=None, before=""):
    rules_block = "\n## Rules\n" + "\n".join(rule_lines) + "\n" if rule_lines is not None else ""
    return ("Two goals run.\n" + before + "\n## All sessions\n| a | b |\n|---|---|\n| x | y |\n" + rules_block +
            "\n## Dependencies\n== alpha ==\n[>] g-run\n\n## Needs you\nNothing needs you\n\n## Coming up\n- soon\n")


def case_4():
    """Done line 4: a check-in that leaves a rule out of its rules block is blocked by the check-in hook."""
    ids = ["S1", "S2", "P1", "P2", "P3", "T2"]
    full = ["%s \u2713 ok" % i for i in ids]
    with tempfile.TemporaryDirectory() as tmp:
        root = clean_repo(tmp)
        out = hook(root, reply_text())
        check("missing section Rules" in out and all(i in out for i in ids), "a check-in with no Rules section is blocked, naming all six rules")
        out = hook(root, reply_text(full[:5]))
        check("missing rule T2 in Rules" in out and "missing rule S1" not in out, "a check-in that leaves T2 out of its Rules section is blocked naming T2")
        out = hook(root, reply_text(full))
        check("missing section Rules" not in out and "missing rule" not in out, "a check-in with all six rules passes the rules check")
        out = hook(root, reply_text(full[1:], before="Machine: pc rules S1 \u2713 ok"))
        check("missing rule S1 in Rules" in out, "a peer machine's S1 line does not stand in for this machine's S1")
        out = hook(root, reply_text().replace("## Dependencies", "```\n## Rules\n" + "\n".join(full) + "\n```\n\n## Dependencies"))
        check("missing section Rules" in out, "a Rules block inside a code fence does not count")
        out = hook(root, reply_text().replace("## Dependencies", "## Rules\n" + "\n".join(full[1:]) + "\n\n## Re-plan\n" + full[0] + "\n\n## Dependencies"))
        check("missing rule S1 in Rules" in out, "a rule line under a later heading (Re-plan) does not count for the Rules section")
        out = hook(root, reply_text(ids))
        check("missing rule S1 in Rules" in out, "bare rule ids with no tick, cross or ? do not count")
        out = hook(root, reply_text(["S1 ? the paused list could not be read"] + full[1:]))
        check("missing rule" not in out, "a ? line counts as a printed rule")
    with tempfile.TemporaryDirectory() as tmp:
        plain = os.path.join(tmp, "plain")
        subprocess.run(["git", "init", "-q", "-b", "main", plain], check=True)
        os.makedirs(os.path.join(plain, ".loop"))
        json.dump({"base": "main"}, open(os.path.join(plain, ".loop", "config.json"), "w"))
        out = hook(plain, reply_text())
        check("Rules" not in out, "a repo with no console is not asked for a Rules section")


def health(root):
    """The console-timer health rule's rows for a repo (the function rules.py registers under that name)."""
    sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "workflow-health", "scripts"))
    import rules
    fn = rules.FUNCTIONS.get("console-timer")
    return fn(root) if fn else None  # None: the rule does not exist yet


def case_5():
    """Done line 5: a console timer log whose last gate-check line is older than 30 minutes fails health and names the console."""
    with tempfile.TemporaryDirectory() as tmp:
        root = clean_repo(tmp)
        log = os.path.join(root, ".loop/alpha-console/timer-log.txt")
        open(log, "w").write("%s gate check: clean\n%s check-in: sent\n" % (stamp(31), stamp(2)))
        rows = health(root) or []
        check(any(r["state"] == "FAIL" and "console" in (r["detail"] + r["subject"]).lower() and "31" in r["detail"] for r in rows),
              "a gate-check line 31 minutes old fails health, names the console and says how long")
        open(log, "w").write("%s gate check: clean\n" % stamp(29))
        check(health(root) is not None and not any(r["state"] == "FAIL" for r in health(root)), "a gate-check line 29 minutes old passes")
        os.remove(log)
        check(any(r["state"] == "FAIL" for r in health(root) or []), "a missing timer log fails health")
        open(log, "w").write("2026-02-30 10:00 gate check: clean\n%s gate check: clean\n" % stamp(5))
        check(health(root) == [], "a gate-check line with an impossible date is skipped, not a crash")
        open(log, "w").write("2099-01-01 00:00 gate check: clean\n")
        check(any(r["state"] == "FAIL" for r in health(root) or []), "a gate-check stamp in the future fails, never passes forever")
        open(log, "w").write("%s gate check: clean\n" % stamp(5))
        check(health(root) == [], "with a fresh gate check and a readable lists file health is clean")
        os.remove(os.path.join(root, ".loop/alpha-console/console.json"))
        check(any(r["state"] == "FAIL" for r in health(root) or []), "a console.file naming a missing lists file fails health")
    with tempfile.TemporaryDirectory() as tmp:
        plain = os.path.join(tmp, "plain")
        subprocess.run(["git", "init", "-q", "-b", "main", plain], check=True)
        os.makedirs(os.path.join(plain, ".loop"))
        json.dump({"base": "main"}, open(os.path.join(plain, ".loop", "config.json"), "w"))
        check(health(plain) == [], "a repo with no console is not checked")
        os.remove(os.path.join(plain, ".loop", "config.json"))
        check(health(plain) == [], "a repo with no config file is not checked and does not crash health")


def machine_lines(root, tmp, name):
    """machines.lines for one machine: publishes its snapshot to origin and returns the check-in's Machine lines."""
    flow = os.path.join(tmp, "flow.json")
    json.dump({"machine_sync": True}, open(flow, "w"))
    code = ("import sys; sys.path.insert(0, %r); import json, machines; print(chr(10).join(machines.lines(%r, json.load(open(%r)), 'Machine: own')))"
            % (SCRIPTS, root, os.path.join(root, ".loop", "config.json")))
    env = dict(os.environ, LOOP_ROLE="worker", LOOP_FLOW=flow, LOOP_MACHINE_NAME=name, HOME=tmp, USERPROFILE=tmp, PATH=fake_bin_path(tmp),
               GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    done = subprocess.run([sys.executable, "-c", code], cwd=root, env=env, capture_output=True, text=True)
    return done.stdout + done.stderr


def forge_peer(root, tmp, name, rules):
    """Publish a peer snapshot by hand, as a hostile or broken machine would, with the given rules field."""
    code = ("import sys, time; sys.path.insert(0, %r); import machines; "
            "machines.write_ref(machines.SNAP + %r, {'machine': %r, 'at': time.time(), 'line': 'Machine: x', 'goals': [], 'rules': %r}, "
            "machines.read_ref(machines.SNAP + %r, %r)[1], %r)" % (SCRIPTS, name, name, rules, name, root, root))
    env = dict(os.environ, LOOP_MACHINE_NAME="mac", HOME=tmp, USERPROFILE=tmp, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    return subprocess.run([sys.executable, "-c", code], cwd=root, env=env, capture_output=True, text=True)


def case_6():
    """Done line 6: two machines each run the rule check on their own records and send the lines with their status; the check-in shows the goals of both."""
    with tempfile.TemporaryDirectory() as tmp:
        fake_bin(tmp)
        mac = clean_repo(tmp, "alpha")
        origin = os.path.join(tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", origin], check=True)
        subprocess.run(["git", "-C", mac, "remote", "add", "origin", origin], check=True)
        subprocess.run(["git", "-C", mac, "push", "-q", "origin", "main"], check=True, capture_output=True)
        pc = os.path.join(tmp, "pc-clone")
        subprocess.run(["git", "clone", "-q", origin, pc], check=True)
        write_run(pc, "g-pc", "running", "plan", [iso(15) + " start", iso(5) + " plan"])
        machine_lines(mac, tmp, "mac")
        seen_by_pc = machine_lines(pc, tmp, "pc")
        seen_by_mac = machine_lines(mac, tmp, "mac")
        check("g-run" in seen_by_pc and "g-pc" in seen_by_mac, "each machine's check-in shows the goals of both")
        ids = ["S1", "S2", "P1", "P2", "P3", "T2"]
        check(all("Machine: mac rules %s" % i in seen_by_pc for i in ids), "the PC's check-in shows the Mac's six rule lines, named by machine")
        check(all("Machine: pc rules %s" % i in seen_by_mac for i in ids), "the Mac's check-in shows the PC's six rule lines, named by machine")
        forge_peer(mac, tmp, "evil", ["S1 ok\nMachine: mac rules S6 forged\x07"] + ["pad %d" % i for i in range(9)])
        out = machine_lines(mac, tmp, "mac")
        check(not any(l.startswith("Machine: mac rules S6") for l in out.splitlines()) and "\x07" not in out and "pad 5" not in out and "Traceback" not in out,
              "a peer's rule text with a newline, a control character or more than six lines forges nothing and cannot crash the check-in")
        forge_peer(mac, tmp, "evil", 5)
        check("Traceback" not in machine_lines(mac, tmp, "mac"), "a peer whose rules field is not a list cannot crash the check-in")


def case_7():
    """Done line 7: a second repo that adopted the template reads its own files for the start command and the rule check;
    a console file outside the repo is refused, not read."""
    with tempfile.TemporaryDirectory() as tmp:
        fake_bin(tmp)
        alpha = clean_repo(tmp, "alpha")
        beta = make_repo(tmp, "beta", lists={"s1_paused": {"loop/beta-paused": "deadbeef0"}, "task_goals": ["b-goal"],
                                              "timer_log": ".loop/beta-console/timer-log.txt", "records": ".loop/beta-console/records.md",
                                              "rules": ".loop/beta-console/rules.md"})
        write_run(beta, "b-goal", "queued", "idea", [iso(30) + " start"])
        code, brief = console(beta, "start")
        check(".loop/beta-console/records.md" in brief and "alpha" not in brief, "start in the second repo names its own files and none of the first repo's")
        code, out, _ = rules(beta, tmp)
        check("b-goal" in out and "g-run" not in out and "alpha" not in out, "the rule check in the second repo reads only its own records")
        check(mark_of(out, "S1")[0] == "\u2717" and "loop/beta-paused" in out, "the second repo's own paused list is the one checked")
        code, out, _ = rules(alpha, tmp)
        check("b-goal" not in out and "beta" not in out, "the first repo's check reads none of the second's")
        cfg = os.path.join(beta, ".loop", "config.json")
        json.dump({"base": "main", "console": {"file": "../elsewhere/console.json"}}, open(cfg, "w"))
        code, out = console(beta, "start")
        check("refused" in out.lower() and "../elsewhere" in out, "a console file outside the repo is refused with a line, not read and not silent")


def home_path_lines(diff_text):
    """Added lines of a diff that hold an absolute home path, by the private scan's own HOME_DIR rule."""
    return [l for l in diff_text.splitlines() if l.startswith("+") and private.HOME_DIR.search(l)]


def toy_lines_lost(top, base):
    """numstat rows of existing toy tests (not this file) that lost a line between the merge base with `base` and HEAD."""
    diff = subprocess.run(["git", "-C", top, "diff", "--numstat", base + "...HEAD", "--", "dev/toy"], capture_output=True, text=True).stdout
    return [l for l in diff.splitlines() if l.split("\t")[1:2] not in (["0"], []) and not l.endswith("test-console.py")]


def case_8():
    """Done line 8, the package line: every script in the skills stays under 20,480 bytes; no existing test was edited or removed."""
    top = os.path.join(HERE, "..", "..")
    big = []
    for base, _, names in os.walk(os.path.join(top, "skills")):
        big += [os.path.join(base, n) for n in names if n.endswith(".py") and "__pycache__" not in base
                and os.path.getsize(os.path.join(base, n)) > 20480]
    added = subprocess.run(["git", "-C", top, "diff", "origin/main...HEAD", "--", "skills", ".loop"], capture_output=True, text=True).stdout
    plant = "+" + os.sep + "Users" + os.sep + "nobody" + os.sep + "file"  # built at run time: a planted added line
    check(home_path_lines(plant) == [plant], "the home-path check catches a planted added line (it is live)")
    check(home_path_lines(added) == [], "no added line under skills or .loop holds an absolute home path")
    check(not big, "every script under skills stays under 20,480 bytes" + (": " + ", ".join(big) if big else ""))
    cut = toy_lines_lost(top, "origin/main")
    check(not cut, "no existing toy test lost a line: %s" % (cut or "none"))
    with tempfile.TemporaryDirectory() as scratch:  # a planted branch that removes a line from an existing toy, in a scratch repo
        g = lambda *a: subprocess.run(["git", "-C", scratch, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), capture_output=True, text=True)
        g("init", "-q", "-b", "main")
        os.makedirs(os.path.join(scratch, "dev", "toy"))
        toy = os.path.join(scratch, "dev", "toy", "test-old.py")
        open(toy, "w").write("a = 1\nb = 2\n")
        g("add", "-A"), g("commit", "-q", "-m", "base")
        g("switch", "-q", "-c", "branch")
        open(toy, "w").write("a = 1\nb = 2\nc = 3\n")
        g("commit", "-qam", "adds a line only")
        check(toy_lines_lost(scratch, "main") == [], "the lost-line check is green on a branch that only adds a line to an existing toy")
        g("switch", "-q", "main")  # main moves on after the fork: a two-dot comparison would call that a lost line
        open(toy, "w").write("a = 1\nb = 2\nd = 4\n")
        g("commit", "-qam", "main moves on")
        g("switch", "-q", "branch")
        check(toy_lines_lost(scratch, "main") == [], "the lost-line check stays green when the base moves on after the fork (merge-base form)")
        open(toy, "w").write("a = 1\nc = 3\n")
        g("commit", "-qam", "removes a line")
        check(len(toy_lines_lost(scratch, "main")) == 1, "the lost-line check is red on a planted branch that removes a line from an existing toy")


def case_9():
    """TD2487: the console-timer health rule is its own unit: console_rule.py holds the rule and its control, rules.py registers them."""
    sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "workflow-health", "scripts"))
    try:
        import console_rule
        import rules
    except ImportError as error:
        check(False, "console_rule.py holds the console-timer rule (%s)" % error)
        return
    check(rules.FUNCTIONS.get("console-timer") is console_rule.console_timer, "rules.py registers console_rule.console_timer under console-timer")
    check(rules.CONTROLS.get("console-timer", (0, 0, None))[2] is console_rule.f_console_timer, "rules.py registers console_rule.f_console_timer as its control")


def case_10():
    """Done line 2, review finding: a cross or ? line also carries the number from the settings, not only a tick line."""
    with tempfile.TemporaryDirectory() as tmp:
        fake_bin(tmp)
        root = clean_repo(tmp)
        git = lambda *a: subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), capture_output=True, text=True)
        git("checkout", "-q", "loop/paused-a")
        git("commit", "-q", "--allow-empty", "-m", "moved")
        git("checkout", "-q", "main")
        write_run(root, "g-queued", "queued", "idea", [iso(20) + " start"])
        write_run(root, "g-run", "running", "plan", [iso(60) + " start", iso(40) + " plan"])
        prs, runs = os.path.join(tmp, "prs.json"), os.path.join(tmp, "runs.json")
        json.dump([{"number": 7, "headRefName": "loop/g-run", "headRefOid": "abc"}], open(prs, "w"))
        json.dump([{"conclusion": "success", "status": "completed", "updatedAt": iso(30), "headSha": "abc"}], open(runs, "w"))
        open(os.path.join(root, ".loop/alpha-console/timer-log.txt"), "w").write("%s gate check: a paused head moved\n" % stamp(5))
        out = rules(root, tmp, FAKE_PRS=prs, FAKE_RUNS=runs)[1]
        want = {"S1": "1 paused goal", "S2": "limit 10", "P1": "limit 30", "P2": "limit 2", "P3": "limit 15", "T2": "limit 0"}
        for rule, text in want.items():
            mark, line = mark_of(out, rule)
            check(mark == "\u2717" and text in line, "%s turns to a cross and its line carries the settings number (%s)" % (rule, text))
        write_run(root, "g-run", "running", "plan", [iso(15) + " start", iso(5) + " plan"])
        open(os.path.join(root, ".git", "loop", "runs", "g-queued.json"), "w").write("{broken")
        mark, line = mark_of(rules(root, tmp)[1], "S2")
        check(mark == "?" and "limit 10" in line, "an unreadable record's ? line carries the settings number too (limit 10)")


def case_11():
    """Review ruling: a refused or unreadable console.file is loud, never silent: the check-in lines are crosses naming it, the hook
    reports it and health fails; an empty console.file (off) is unchanged."""
    ids = ["S1", "S2", "P1", "P2", "P3", "T2"]
    with tempfile.TemporaryDirectory() as tmp:
        outside = os.path.join(tmp, "outside")
        os.makedirs(outside)
        values = {"a relative path with ..": "../x.json", "an absolute path": os.path.join(outside, "x.json"),
                  "a path leaving the repo by a link": ".loop/out-link/x.json", "a missing lists file": ".loop/none.json"}
        for what, value in values.items():
            root = clean_repo(tmp, "r" + str(abs(hash(what)) % 1000))
            os.symlink(outside, os.path.join(root, ".loop", "out-link"))
            json.dump({"base": "main", "console": {"file": value}}, open(os.path.join(root, ".loop", "config.json"), "w"))
            code = "import sys; sys.path.insert(0, %r); import console_rules; print(chr(10).join(console_rules.lines(%r)))" % (SCRIPTS, root)
            out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=dict(os.environ, HOME=tmp)).stdout
            shown = [l for l in out.splitlines() if l.strip()]
            check(len(shown) == 6 and all(l.split(" ")[1] == "\u2717" and "console file" in l for l in shown) and [l.split(" ")[0] for l in shown] == ids,
                  "%s: the check-in's six rule lines are visible crosses naming the console file" % what)
            check("console file" in hook(root, reply_text()), "%s: the hook's Rules check reports the console file" % what)
            check(any(r["state"] == "FAIL" for r in (health(root) or [])), "%s: health console-timer FAILs, not silent" % what)
        off = clean_repo(tmp, "off")
        json.dump({"base": "main", "console": {"file": ""}}, open(os.path.join(off, ".loop", "config.json"), "w"))
        check("console file" not in hook(off, reply_text()) and (health(off) or []) == [], "an empty console.file (off) is unchanged: no hook report, health quiet")


def case_12():
    """Review redo (a16077773) findings that made the code wrong: a NUL in console.file, a start with an unreadable lists file, a hook
    that swallows its own error, one unreadable record hiding another goal's cross, a bad gate_stale in health."""
    with tempfile.TemporaryDirectory() as tmp:
        fake_bin(tmp)
        root = clean_repo(tmp, "n1")
        cfgp = os.path.join(root, ".loop", "config.json")
        json.dump({"base": "main", "console": {"file": "a\x00b"}}, open(cfgp, "w"))
        code = "import sys; sys.path.insert(0, %r); import console_rules; print(chr(10).join(console_rules.lines(%r)))" % (SCRIPTS, root)
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=dict(os.environ, HOME=tmp))
        shown = [l for l in done.stdout.splitlines() if l.strip()]
        check("Traceback" not in done.stderr and len(shown) == 6 and all("console file" in l for l in shown), "a NUL in console.file gives six loud lines, no crash")
        check("console file" in hook(root, reply_text()), "a NUL in console.file is reported by the hook")
        check(any(r["state"] == "FAIL" for r in (health(root) or [])), "a NUL in console.file FAILs health")
        out = console(root, "rules")
        check("Traceback" not in out[1] and out[0] == 1, "a NUL in console.file: console.py rules refuses without a traceback")
        # start with a set console.file whose lists file is missing: it says so, not the package defaults
        root2 = clean_repo(tmp, "n2")
        os.remove(os.path.join(root2, ".loop", "n2-console", "console.json"))
        code2, out2 = console(root2, "start")
        check(code2 == 1 and "cannot be read" in out2, "start with a missing lists file says it cannot be read and exits 1, not the package defaults")
        # the hook never swallows its own failure
        sys.path.insert(0, SCRIPTS)
        import reply_hook
        saved = sys.modules.get("console_rules")
        class Boom:  # a console_rules whose hook_problems raises
            @staticmethod
            def hook_problems(text, cwd):
                raise RuntimeError("boom")
        sys.modules["console_rules"] = Boom
        try:
            got = reply_hook.left_out(reply_text(), root2)
        finally:
            sys.modules["console_rules"] = saved if saved else sys.modules.pop("console_rules", None)
        check(any("could not run" in l for l in got), "a failing Rules check is reported by the hook ('could not run'), not swallowed")
        # one unreadable record does not hide another goal's cross
        root3 = clean_repo(tmp, "n3")
        write_run(root3, "g-run", "running", "plan", [iso(60) + " start", iso(40) + " plan"])
        open(os.path.join(root3, ".git", "loop", "runs", "g-queued.json"), "w").write("{broken")
        out3 = rules(root3, tmp)[1]
        mark, line = mark_of(out3, "P1")
        check(mark == "\u2717" and "g-run" in line, "P1 still names the silent goal when another record is unreadable")
        # health: a bad gate_stale falls back to 30, with the right message
        root4 = clean_repo(tmp, "n4")
        json.dump({"base": "main", "console": {"file": ".loop/n4-console/console.json", "gate_stale": "abc"}}, open(os.path.join(root4, ".loop", "config.json"), "w"))
        open(os.path.join(root4, ".loop/n4-console/timer-log.txt"), "w").write("%s gate check: clean\n" % stamp(31))
        rows = health(root4) or []
        check(any(r["state"] == "FAIL" and "31" in r["detail"] and "lists file" not in r["detail"] for r in rows), "a bad gate_stale falls back to 30 and health says how long ago the gate check ran")


CASES = {"1": case_1, "2": case_2, "3": case_3, "4": case_4, "5": case_5, "6": case_6, "7": case_7, "8": case_8, "9": case_9, "10": case_10, "11": case_11, "12": case_12}
for key in (sys.argv[1:] or sorted(CASES)):
    CASES[key]()
sys.exit(1 if failed else 0)
