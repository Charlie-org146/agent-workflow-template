#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-monitoring/scripts/hourly.py skills/workflow-monitoring/scripts/page.py
"""hourly-outcome-log: every hourly run leaves exactly one line in hourly-ticks.log (UTC time, outcome sent|held|quiet|failed, a constant
code) and never a name, address, subject, text or path; the email, the mail ledger and hourly.json are untouched; a log path that is a
symlink, hard link, pipe or folder changes nothing. A local mail-service stub stands in for the mail; no real mail, its own HOME.
`--goal-only` runs only the three one-time checks against the base branch (no land row calls it).
TOY_MON=<scripts folder> runs the same cases against another copy of the scripts (the old code, to see them red)."""
import ast
import hashlib
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
MON = os.environ.get("TOY_MON") or os.path.join(top, "skills", "workflow-monitoring", "scripts")
HOURLY, H, ADDR = os.path.join(MON, "hourly.py"), 3600, "owner.fixture@example.test"
FAKE_NAME, FAKE_PATH = "Fakename Qx", "/home-fixture/secret-folder"
GOAL_ONLY = "--goal-only" in sys.argv
failed, posts, stub = [], [], {"status": 200}


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    ok or failed.append(text)


class Stub(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        posts.append(json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}"))
        ok = stub["status"] == 200
        body = b'{"success": true, "result": {}}' if ok else b'{"success": false, "errors": [{"code": 1, "message": "no"}]}'
        self.send_response(stub["status"])
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()
LINE = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ hourly (sent|held|quiet|failed) [A-Z_]+$")
TEXT = ("2 running, 1 waiting on you\n  goals\n\nAll sessions\n| session | repo | for | status | progress | left | latest |\n|---|---|---|---|---|---|---|\n"
        "| background | tpl | Fix the flag (fix-flag) | running | build 3/8 | 1h10m, ETA 14:30 | step build |\n\nTasks\n"
        "- The flag task: running, 0 of 1 goals finished, ETA 14:30\n    fix-flag building\n\nNeeds you\n\nComing up\n- fix-flag: finish build\n")


def new_repo(tmp, name):
    root = os.path.join(tmp, name)
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    os.makedirs(os.path.join(root, ".git", "loop", "runs"))
    os.makedirs(os.path.join(root, ".loop", "tasks"))
    open(os.path.join(root, ".loop", "tasks", "task-1.md"), "w").write("# The flag task\n\n- Feature: X\n- Release: v1.2.0\n- Goals: fix-flag\n")
    return root


with tempfile.TemporaryDirectory() as tmp:
    flow, env_file, names, gh = (os.path.join(tmp, n) for n in ("flow.json", "mail.env", "names.txt", "gh-stub"))
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=flow, DIGEST_MAIL_RETRY_SECONDS="0", LOOP_PRIVATE_NAMES=names,
               DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1], LOOP_HOURLY_GH=gh)
    for name in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "DIGEST_SMTP_TEST_PORT", "LOOP_ROLE", "LOOP_MAIL_ENV"):
        env.pop(name, None)

    def write(path, text, mode=None):
        with open(path, "w") as f:
            f.write(text)
        mode and os.chmod(path, mode)

    def mailenv(to=ADDR):
        write(env_file, "DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % to, 0o600)

    write(gh, "#!/bin/sh\necho '[]'\n", 0o755)
    write(names, "# no names\n")
    write(flow, json.dumps({"notify_email": True}))
    mailenv()
    T0 = 1_800_000_000 // H * H + 120

    def tick(root, text, at, mon=None):
        script = os.path.join(mon or MON, "hourly.py")
        return subprocess.run([sys.executable, script, "tick", "--root", root, "--now", str(at), "--test-mail-env", env_file], input=text, cwd=root, env=env, capture_output=True, text=True, timeout=60)

    def child(root, text, at, patch):
        """hourly.tick in a child python with one function replaced inside that child only."""
        code = ("import sys,json,time,subprocess,os\nsys.path.insert(0, %r)\nimport hourly, mailbox, notify, page, mail_template, email_model, live_board as lb\n%s\n"
                "sys.exit(hourly.tick(%r, %r, %r, %r))") % (MON, patch, root, text, env_file, at)
        return subprocess.run([sys.executable, "-c", code], cwd=root, env=env, capture_output=True, text=True, timeout=60)

    def lines(root):
        try:
            return open(os.path.join(root, ".git", "loop", "hourly-ticks.log")).read().splitlines()
        except OSError:
            return []

    def last(root):
        got = lines(root)
        return " ".join(got[-1].split()[2:]) if got else "no line"

    if GOAL_ONLY:  # one-time proofs of done lines 2 and 4 against the base branch; run by hand at this goal's review and qa, by no land row
        base = subprocess.run(["git", "merge-base", "HEAD", "origin/main"], cwd=top, capture_output=True, text=True).stdout.strip() or "HEAD~1"
        old = os.path.join(tmp, "old")
        os.makedirs(old)
        arc = subprocess.run(["git", "archive", base, "skills"], cwd=top, capture_output=True)
        subprocess.run(["tar", "-x", "-C", old], input=arc.stdout, check=True)
        out = {}
        for tag, mon in (("old", os.path.join(old, "skills", "workflow-monitoring", "scripts")), ("new", os.path.join(top, "skills", "workflow-monitoring", "scripts"))):
            os.makedirs(os.path.join(tmp, "eq-" + tag))
            r = new_repo(os.path.join(tmp, "eq-" + tag), "same-name")  # the subject names the repo folder, so both copies use one name
            posts.clear()
            tick(r, TEXT, T0, mon)
            tick(r, TEXT, T0 + H, mon)
            led = os.path.join(r, ".git", "loop", "hourly.json")
            out[tag] = (json.dumps(posts, sort_keys=True), open(led).read() if os.path.exists(led) else "")
        for i in (0, 1):
            out["old"][i] != out["new"][i] and print("   DIFF", i, out["old"][i][:300], "|||", out["new"][i][:300])
        check(out["old"][0] != "[]" and out["old"] == out["new"], "the emails the stub got and hourly.json are byte-equal between main's code and this code")
        here_page = open(os.path.join(top, "skills", "workflow-monitoring", "scripts", "page.py"), "rb").read()
        base_page = subprocess.run(["git", "show", "%s:skills/workflow-monitoring/scripts/page.py" % base], cwd=top, capture_output=True).stdout
        check(hashlib.sha256(here_page).digest() == hashlib.sha256(base_page).digest(), "page.py is byte-identical to the base branch's")
        added = subprocess.run(["git", "diff", "--name-status", base, "--", "skills"], cwd=top, capture_output=True, text=True).stdout.split("\n")
        check(not [x for x in added if x.startswith("A")], "no new file under skills/ since the base branch")
        print("FAILED: %d" % len(failed) if failed else "ALL PASSED")
        sys.exit(1 if failed else 0)

    # --- done line 1 and 3: each outcome, in a real tick through the command line
    r = new_repo(tmp, "q1")
    write(flow, json.dumps({"notify_email": False}))
    tick(r, TEXT, T0)
    check(last(r) == "quiet QUIET_OFF" and len(lines(r)) == 1, "notify off leaves one line: quiet QUIET_OFF (%s)" % last(r))
    write(flow, json.dumps({"notify_email": True}))
    r = new_repo(tmp, "q2")
    tick(r, "nothing to do\n", T0)
    check(last(r) == "quiet QUIET_NO_CHECKIN", "a check-in with no Coming up leaves quiet QUIET_NO_CHECKIN (%s)" % last(r))
    r = new_repo(tmp, "q3")
    write(env_file, "")
    tick(r, TEXT, T0)
    check(last(r) == "held HELD_NO_MAIL_ENV", "no usable mail.env leaves held HELD_NO_MAIL_ENV (%s)" % last(r))
    mailenv()
    r = new_repo(tmp, "s1")
    posts.clear()
    got = tick(r, TEXT, T0)
    first = lines(r)
    check(len(posts) == 1 and len(first) == 1 and first[0].endswith("sent SENT_OK") and LINE.match(first[0]) and first[0].startswith("2027-"),
          "a sent email leaves one line, the tick's own UTC time and sent SENT_OK (%s)" % (first or got.stderr[-200:]))
    tick(r, TEXT, T0 + 60)
    check(len(lines(r)) == 2 and lines(r)[1].endswith("quiet QUIET_ALREADY_SENT") and len(posts) == 1, "a second tick in the same hour leaves a second line, quiet QUIET_ALREADY_SENT, and no second email")
    tick(r, TEXT, T0 + H)
    check(last(r) == "sent SENT_UNCHANGED", "the next hour with nothing changed leaves sent SENT_UNCHANGED (%s)" % last(r))
    write(names, "%s\n" % FAKE_NAME)
    tick(r, TEXT.replace("fix-flag building", "fix-flag building %s" % FAKE_NAME), T0 + 2 * H)
    check(last(r) == "held HELD_PRIVATE_SCAN", "a private name in the check-in leaves held HELD_PRIVATE_SCAN, the held line going out (%s)" % last(r))
    write(names, "# no names\n")
    r = new_repo(tmp, "u1")
    write(names, "# no names\n")
    tick(r, TEXT + "\n%s\n" % FAKE_NAME, T0)
    write(names, "%s\n" % FAKE_NAME)
    tick(r, TEXT + "\n%s\n" % FAKE_NAME, T0 + H)
    check(last(r) == "held HELD_PRIVATE_SCAN" and "UNCHANGED" not in " ".join(lines(r)[1:]), "an unchanged body that the scan then refuses is held HELD_PRIVATE_SCAN, never SENT_UNCHANGED (%s)" % last(r))
    write(names, "# no names\n")
    r = new_repo(tmp, "f1")
    stub["status"] = 400
    tick(r, TEXT, T0)
    tick(r, TEXT, T0 + 30)
    tick(r, TEXT, T0 + 60)
    stub["status"] = 200
    got = lines(r)
    check(len(got) == 3 and all(x.split()[2] == "failed" and x.split()[3].startswith("SEND_ERROR_") for x in got[:2]) and got[2].endswith("quiet QUIET_RETRIES_DONE"),
          "two failed sends leave failed SEND_ERROR_* lines, then the third tick is quiet QUIET_RETRIES_DONE (%s)" % got)

    # --- hard exits, each driven with one function replaced inside a child process
    cases = [
        ("HELD_LEDGER_UNREADABLE", "held", "def boom(*a, **k):\n    raise ValueError('x')\nmailbox.ledger = boom"),
        ("HELD_TEMPLATE", "held", "def boom(*a, **k):\n    raise mail_template.Refused('x')\nemail_model.hourly = boom"),
        ("HELD_COMPOSE_ERROR", "held", "def boom(*a, **k):\n    raise ValueError('x')\nemail_model.hourly = boom"),
        ("HELD_BARE_REFUSED", "held", "hourly.gate.outgoing_refusal = lambda units: ['x']"),
        ("HELD_STAGE_FOLDER", "held", "hourly.stage_dir = lambda folder: None"),
        ("SEND_UNKNOWN", "failed", "real = mailbox.ledger\nn = [0]\nclass All(dict):\n    def __contains__(self, k):\n        return True\n"
         "def led(*a, **k):\n    n[0] += 1\n    return real(*a, **k) if n[0] == 1 else ({'sent': All()},)\nmailbox.ledger = led\n"
         "real_run = subprocess.run\ndef run(cmd, *a, **k):\n    if 'page.py' in ' '.join(map(str, cmd)):\n        raise subprocess.TimeoutExpired('x', 1)\n    return real_run(cmd, *a, **k)\nhourly.subprocess.run = run"),
        ("SEND_ERROR_OTHER", "failed", "real_run = subprocess.run\nclass R:\n    returncode = 0\n    stdout = 'RESULT %s %s'\n"
         "def run(cmd, *a, **k):\n    return R() if 'page.py' in ' '.join(map(str, cmd)) else real_run(cmd, *a, **k)\nhourly.subprocess.run = run" % (FAKE_NAME.replace(" ", "-"), FAKE_PATH)),
        ("TICK_EXCEPTION", "failed", "def boom(*a, **k):\n    raise RuntimeError('mailer gone')\nnotify.mailer = boom"),
        ("SENT_OK", "sent", "def boom(*a, **k):\n    raise RuntimeError('after the send')\npage.update = boom"),
    ]
    for code, outcome, patch in cases:
        r = new_repo(tmp, "h-" + code.lower())
        done = child(r, TEXT, T0, patch)
        got = lines(r)
        raised = code in ("TICK_EXCEPTION", "SENT_OK")
        ok = got == [got[0]] if got else False
        ok = ok and got[0].endswith("%s %s" % (outcome, code)) and LINE.match(got[0]) and (done.returncode != 0) == raised
        check(ok, "%s leaves exactly one line: %s %s%s (%s)" % (code, outcome, code, ", and the run still raises" if raised else "", got or done.stderr[-160:]))
        check(FAKE_NAME.replace(" ", "-") not in "\n".join(got) and FAKE_PATH not in "\n".join(got), "%s: no planted name or path is in the line" % code)

    # --- done line 3: planted strings never reach the file; line 4: file safety and the email unchanged
    r = new_repo(tmp, "n1")
    mailenv("%s@example.test" % "fakeperson.fixture")
    tick(r, TEXT.replace("fix-flag", "fix-flag-%s" % FAKE_PATH.strip("/").replace("/", "-")), T0)
    blob = "\n".join(lines(r))
    check(blob != "" and not any(x in blob for x in ("fakeperson", "home-fixture", "fix-flag", "flag task", "example.test", "cf-token", "Fix the flag")), "no address, goal name, path, subject, email text or secret is in the log")
    mailenv()
    r = new_repo(tmp, "a1")
    loop = os.path.join(r, ".git", "loop")
    os.rename(loop, loop + "-gone")
    child(r, "nothing\n", T0, "pass")
    check(last(r) == "quiet QUIET_NO_CHECKIN", "an absent loop folder is made and the line is written (%s)" % last(r))
    for kind in ("symlink", "hardlink", "fifo", "folder", "readonly"):
        r = new_repo(tmp, "k-" + kind)
        loop = os.path.join(r, ".git", "loop")
        target, log = os.path.join(loop, "mail-ledger.json"), os.path.join(loop, "hourly-ticks.log")
        write(target, '{"sent": {}}\n')
        before = open(target, "rb").read()
        {"symlink": lambda: os.symlink(target, log), "hardlink": lambda: os.link(target, log), "fifo": lambda: os.mkfifo(log),
         "folder": lambda: os.mkdir(log), "readonly": lambda: os.chmod(loop, 0o500)}[kind]()
        done = tick(r, "nothing\n", T0)
        os.chmod(loop, 0o700)
        check(done.returncode == 0 and open(target, "rb").read() == before, "a log path that is a %s: the run ends normally and the ledger is byte-equal" % kind)

    # a failing log never changes the email or the state: a full send with the log path a folder still sends once and records the hour
    r = new_repo(tmp, "lg1")
    os.mkdir(os.path.join(r, ".git", "loop", "hourly-ticks.log"))
    posts.clear()
    done = tick(r, TEXT, T0)
    try:
        hr = json.load(open(os.path.join(r, ".git", "loop", "hourly.json")))
    except (OSError, ValueError):
        hr = {}
    check(done.returncode == 0 and len(posts) == 1 and hr.get("sent_bucket") == T0 // H, "a log that cannot be written changes nothing: the email still goes once and the hour is recorded")

    # The three checks of --goal-only compare this change with its base branch ("nothing else changed", done lines 2 and 4). They are one-time
    # proofs for this goal's own review and qa, so no land row calls them: the default run skips them, and `--goal-only` runs only them.
    # On main or on a later goal they would compare main with main, or go red for that goal's own page.py or email change.
    print("NOTE: the change-only checks (emails byte-equal with the base's code, page.py identical, no new file under skills/) run with --goal-only, at this goal's review and qa")
    check(os.path.getsize(os.path.join(MON, "hourly.py")) < 20480, "hourly.py is under the 20,480-byte line")
    tree = ast.parse(open(HOURLY).read())
    fn = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_tick"]
    rets = [n for f in fn for n in ast.walk(f) if isinstance(n, ast.Return)]
    check(bool(rets) and all(isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "_end" for n in rets), "every return in _tick goes through _end")

print("FAILED: %d" % len(failed) if failed else "ALL PASSED")
sys.exit(1 if failed else 0)
