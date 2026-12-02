#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-monitoring/scripts/email_sources.py skills/workflow-monitoring/scripts/email_model.py skills/workflow-monitoring/scripts/machines.py skills/workflow-monitoring/scripts/machines_snapshot.py skills/workflow-monitoring/scripts/hourly.py skills/workflow-monitoring/scripts/mail_html.py skills/workflow-monitoring/templates/hourly.txt docs/wiki/How-to-use-Monitoring.md
"""hourly-email-live-sources: each section of the hourly email comes from its one live source, never from the check-in text or a
stale run record. A fixture repo (run records, tasks, an owner-items file named by LOOP_OWNER_ITEMS, a gh stub through LOOP_HOURLY_GH,
a second machine's snapshot ref) is rendered through hourly.summary; the check-in text carries lines no section may show. A local
mail stub stands in for the sender: no real mail, no network, no flow file of the owner (LOOP_FLOW and HOME point at the temp folder)."""
import ast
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
MON = os.path.join(top, "skills", "workflow-monitoring", "scripts")
HOURLY, H = os.path.join(MON, "hourly.py"), 3600
T = 1_800_000_000 // H * H + 120
DEFER = "not yet from a live source (later goal)"
ADDR = "owner.fixture@example.test"
failed, posts, stub = [], [], {"status": 200}


def check(ok, text, seen=""):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)
        os.environ.get("TOY_DEBUG") and print("   DEBUG", str(seen)[:3000])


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


def iso(at):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at))


# The check-in text: every goal, task, need and coming-up line here is one no section may show (done line 1).
CHECKIN = ("4 running, 2 waiting on you, 1 queued; pool: 9 free, 1 busy\nMachine: RAM 1.0 GB\n\nAll sessions\n"
           "| session | repo | for | status | progress | left | latest |\n|---|---|---|---|---|---|---|\n"
           "| background | tpl | Ghost goal (checkin-ghost) | running | build 3/8 | 1h, ETA 14:30 | s |\n"
           "| background | tpl | Merged one (merged-one) | running | build 3/8 | 1h, ETA 14:30 | s |\n"
           "| background | tpl | Closed one (closed-one) | running | build 3/8 | 1h, ETA 14:30 | s |\n"
           "| background | tpl | Paused one (paused-one) | running | build 3/8 | 1h, ETA 14:30 | s |\n"
           "| background | tpl | Stopped one (stopped-one) | running | build 3/8 | 1h, ETA 14:30 | s |\n"
           "| background | tpl | Over one (over-one) | running | build 3/8 | 1h, ETA 14:30 | s |\n"
           "| background | tpl | Quiet one (quiet-one) | running | build 3/8 | 1h, ETA 14:30 | s |\n"
           "\nTasks\n- Ghost task: running, 0 of 1 goals finished, ETA -\n    checkin-ghost building\n\nNeeds you\n"
           "1. checkin-ghost asks: a ghost question only the check-in holds?; options: \"a\"; recommended: a [none]\n\n"
           "Coming up\n- Ghost coming line\n")
HEADS = ["🔥 CRITICAL PATH", "⚠️ NEEDS YOU", "🔗 WHAT BLOCKS WHAT", "📋 TASKS", "🎯 GOALS", "✅ MERGED TODAY", "❓ UNKNOWN RIGHT NOW",
         "🗣️ TODAY YOU ASKED FOR", "⏰ MISSED AND SLIPPED", "🗓️ LATER (v1.2.0)", "🚧 NO TASK NUMBER YET", "📦 RELEASES AND COMING UP"]


def sec(body, head):
    """The lines under one heading, up to the blank line before the next."""
    part = body.split("\n" + head + "\n", 1)
    return part[1].split("\n\n", 1)[0] if len(part) == 2 else None


def heads_of(text):
    return [x for x in text.split("\n") if x and not x.startswith(" ")]


with tempfile.TemporaryDirectory() as tmp:
    tmp = os.path.realpath(tmp)
    git = lambda cwd, *a, **k: subprocess.run(["git", "-c", "commit.gpgsign=false"] + list(a), cwd=cwd, capture_output=True, text=True, **k)

    def write(path, text, mode=None):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        mode and os.name != "nt" and os.chmod(path, mode)

    def make_repo(name, plan, tasks):
        root = os.path.join(tmp, name)
        git(tmp, "init", "-q", "-b", "main", root)
        git(root, "remote", "add", "origin", os.path.join(tmp, "never-contacted.git"))
        os.makedirs(os.path.join(root, ".loop", "tasks"))
        os.makedirs(os.path.join(root, ".git", "loop", "runs"))
        write(os.path.join(root, ".loop", "plan.md"), plan)
        for slug, text in tasks.items():
            write(os.path.join(root, ".loop", "tasks", slug + ".md"), text)
        return root

    root = make_repo("toyrepo", "## Group: G\n1. The flag task | Gives a flag | v1.1.0\n2. Second task | Gives two | v1.1.0\nOrder: 1, 2\n",
                     {"task-1": "# The flag task\n\n- Feature: X\n- Release: v1.1.0\n- Source: s\n- Goals: live-one, late-one\n",
                      "task-2": "# Second task\n\n- Feature: X\n- Release: v1.1.0\n- Source: s\n- Goals: noeta-one\n- Depends on: 1\n"})
    runs = os.path.join(root, ".git", "loop", "runs")

    def run(slug, **kw):
        rec = dict(slug=slug, goal="Goal %s" % slug, status="running", step="build", worker="session", session={"name": "w-" + slug}, updated=iso(T - 60))
        rec.update(kw)
        write(os.path.join(runs, slug + ".json"), json.dumps(rec))

    started = lambda minutes: [iso(T - minutes * 60) + " start build"]
    run("live-one", eta={"minutes": 100}, log=started(30))               # running, live, open, in time
    run("late-one", eta={"minutes": 60}, log=started(90))                # past its ETA, within 2 x: running, marked
    run("over-one", eta={"minutes": 30}, log=started(90))                # over 2 x its ETA: not running
    run("paused-one", eta={"minutes": 100}, log=started(10), hold_at=iso(T - 600))
    run("stopped-one", status="stopped", eta={"minutes": 100}, log=started(10))
    run("merged-one", eta={"minutes": 100}, log=started(10))             # its pull request merged
    run("closed-one", eta={"minutes": 100}, log=started(10))             # its pull request closed
    run("quiet-one", updated=iso(T - 5 * H))                             # no ETA: judged by silence
    run("noeta-one")                                                     # no ETA, a recent word: running

    def snap(at, goals):
        blob = git(root, "hash-object", "-w", "--stdin", input=json.dumps({"machine": "mac-fixture", "at": at, "line": "Machine: x", "goals": goals, "rules": []})).stdout.strip()
        git(root, "update-ref", "refs/loop/snapshot/mac-fixture", blob)

    FAR = [{"slug": "far-goal", "status": "running", "step": "review", "moved_to": "", "worker": "session far-worker", "eta": 120, "hold_at": "", "held_at": "", "last": iso(T - 400), "spent": 40}]
    snap(T - 300, FAR)

    gh_py, GH = os.path.join(tmp, "ghstub.py"), os.path.join(tmp, "gh.cmd" if os.name == "nt" else "gh")

    def ghstub(prs, code=0):
        write(gh_py, "import sys\nsys.stdout.write(%r)\nsys.exit(%d)\n" % (json.dumps(prs) if prs is not None else "", code))
        if os.name == "nt":
            write(GH, '@"%s" "%s" %%*\n' % (sys.executable, gh_py))
        else:
            write(GH, "#!/bin/sh\nexec '%s' '%s' \"$@\"\n" % (sys.executable, gh_py), 0o755)

    PRS = [{"number": 6001, "headRefName": "loop/merged-one", "state": "MERGED", "mergedAt": iso(T - 600)},
           {"number": 6002, "headRefName": "loop/closed-one", "state": "CLOSED", "mergedAt": None},
           {"number": 6003, "headRefName": "loop/live-one", "state": "OPEN", "mergedAt": None},
           {"number": 9, "headRefName": "loop/ancient", "state": "MERGED", "mergedAt": "2020-01-01T00:00:00Z"}]
    ghstub(PRS)
    items = os.path.join(tmp, "owner-items.txt")
    write(items, "1. toyrepo v1.1.0 · The flag task · live-one: keep the old flag? Type in w-live-one: keep\n"
                 "2. otherrepo v9.9 · Not ours · far-away: another repo's item Type in s: x\n")
    flow_sync, flow_tick = os.path.join(tmp, "flow-sync.json"), os.path.join(tmp, "flow.json")
    write(flow_sync, json.dumps({"machine_sync": True}))
    write(flow_tick, json.dumps({"notify_email": True}))
    names, env_file = os.path.join(tmp, "private-names.txt"), os.path.join(tmp, "mail.env")
    write(names, "# no names\n")
    write(env_file, "DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % ADDR, 0o600)
    ENV = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=flow_sync, LOOP_MACHINE_NAME="pc-fixture", LOOP_HOURLY_GH=GH, LOOP_OWNER_ITEMS=items,
               LOOP_PRIVATE_NAMES=names, DIGEST_MAIL_RETRY_SECONDS="0", DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1],
               PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    if hasattr(time, "tzset"):  # POSIX: TZ pinned for the child and this process alike
        ENV["TZ"] = os.environ["TZ"] = "UTC"
        time.tzset()
    for name in ("CLAUDE_SESSION_ID", "LOOP_POD_ID", "LOOP_ROLE", "LOOP_SESSION_QUIET", "DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID",
                 "CLOUDFLARE_EMAIL_TOKEN", "LOOP_MAIL_ENV", "GIT_DIR", "LOOP_SCHEDULE_HOME"):
        ENV.pop(name, None)
    NEXT = time.strftime("%H:00", time.localtime(T + H))  # TZ is not settable on every system: the hour strings are computed, everything else pinned
    HOUR = time.strftime("%H:00", time.localtime(T))

    def summary(repo=None, now=T, since=T - H, **over):
        env = dict(ENV)
        for k, v in over.items():
            env.pop(k, None) if v is None else env.__setitem__(k, v)
        code = ("import sys; sys.path.insert(0, %r); import hourly; s, b = hourly.summary(sys.stdin.read(), %d, %d, %r, True); "
                "sys.stdout.buffer.write((s + chr(10) + '@@@' + chr(10) + b).encode('utf-8'))" % (MON, since, now, repo or root))
        done = subprocess.run([sys.executable, "-c", code], input=CHECKIN.encode("utf-8"), cwd=repo or root, env=env, capture_output=True)
        out = done.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
        subject, _, body = out.partition("\n@@@\n")
        return subject, body, done.stderr.decode("utf-8", "replace")[-800:]

    subject, body, err = summary()
    flat = " ".join(body.split())
    goals = sec(body, "🎯 GOALS") or ""
    running = [x for x in heads_of(goals) if not x.startswith("not running")]
    idle = " ".join(" ".join(x for x in goals.split("\n") if x.startswith("not running") or x.startswith("  ") and not x.startswith("   ")).split())
    SLUGS = ("checkin-ghost", "live-one", "late-one", "over-one", "paused-one", "stopped-one", "merged-one", "closed-one", "quiet-one", "noeta-one", "far-goal")
    named = lambda rows: sorted(s for s in SLUGS if any(re.search(r"(?<![\w-])%s(?![\w-])" % s, x) for x in rows))
    one = lambda text: " ".join((text or "").split())

    # --- done line 1: one source per section, never the check-in text
    check(body.startswith("📊 ") and all(sec(body, h) is not None for h in HEADS), "the body holds every heading of the template", body or err)
    check("checkin-ghost" not in body and "ghost question" not in body and "Ghost task" not in body and "Ghost coming line" not in body,
          "a goal, task, need or coming-up line present only in the check-in text never shows", body)
    check(sec(body, "⚠️ NEEDS YOU") == "🔥1 v1.1.0 · The flag task · live-one: keep the old flag?\n  Type in w-live-one: keep\n   toyrepo · blocks 2 · ⏱️ —",
          "NEEDS YOU holds exactly this repo's one owner item, from the owner's open-items file", sec(body, "⚠️ NEEDS YOU"))
    check(sec(body, "📦 RELEASES AND COMING UP") == DEFER and sec(body, "⏰ MISSED AND SLIPPED") == DEFER,
          "the Releases and coming up, and Missed and slipped headings each print exactly 'not yet from a live source (later goal)'", (sec(body, "📦 RELEASES AND COMING UP"), sec(body, "⏰ MISSED AND SLIPPED")))
    EM, ES = os.path.join(MON, "email_model.py"), os.path.join(MON, "email_sources.py")
    funcs = {f.name: f for f in ast.walk(ast.parse(open(EM, encoding="utf-8").read())) if isinstance(f, ast.FunctionDef)}
    reads = []
    for stmt in funcs["build"].body if "build" in funcs else []:
        if "text" in {n.id for n in ast.walk(stmt) if isinstance(n, ast.Name)}:
            targets = {n.id for t in getattr(stmt, "targets", []) for n in ast.walk(t) if isinstance(n, ast.Name)}
            targets <= {"head", "pool", "ram"} and isinstance(stmt, ast.Assign) or reads.append(ast.dump(stmt)[:80])
    src_es = open(ES, encoding="utf-8").read() if os.path.exists(ES) else ""
    es_funcs = [f for f in ast.walk(ast.parse(src_es)) if isinstance(f, ast.FunctionDef)] if src_es else []
    check(bool(src_es) and "build" in funcs and not reads and not {"section", "table", "check_tasks"} & set(funcs) and not any(a.arg == "text" for f in es_funcs for a in f.args.args)
          and not re.search(r"Needs you|All sessions|Coming up", src_es), "no function of email_model.py or email_sources.py reads the check-in text for a section: build uses it for the header line only", reads or sorted({"section", "table", "check_tasks"} & set(funcs)))
    sources = {}
    if src_es:
        sys.path.insert(0, MON)
        try:
            import email_sources  # noqa: E402  guarded: absent on 63269c7f0, where this case is red, not an ImportError
            sources = email_sources.SOURCES
        except Exception as e:  # noqa: BLE001
            sources = {"error": type(e).__name__}
    wiki = open(os.path.join(top, "docs", "wiki", "How-to-use-Monitoring.md"), encoding="utf-8").read()
    check(sorted(sources) == ["GOALS", "MERGED TODAY", "NEEDS YOU", "TASKS", "WHAT BLOCKS WHAT"] and all(v in wiki for v in sources.values())
          and all(x in wiki for x in ("LOOP_OWNER_ITEMS", "email_stale_after", DEFER, "machine_sync")), "each section names its one source in code, and the docs name the same source", sources)

    # --- done line 2: only a running, live, open, in-time goal is listed as running
    check(named(running) == ["far-goal", "late-one", "live-one", "noeta-one"],
          "only running, live, open, in-time goals are listed as running: merged, closed, paused, stopped, over 2 x ETA and silent ones are not", running)
    check(all(idle.count("%s (%s)" % (s, w)) == 1 for s, w in (("closed-one", "closed"), ("over-one", "over 2 x ETA"), ("paused-one", "paused"), ("quiet-one", "silent"), ("stopped-one", "stopped"))),
          "each goal that is not running is listed once under its real state", idle)
    check("merged-one" not in goals and "#6001 merged-one" in (sec(body, "✅ MERGED TODAY") or "") and "ancient" not in body, "a goal whose pull request merged is listed once, under merged today, and an old merge is left out", sec(body, "✅ MERGED TODAY"))
    late = [x for x in running if "late-one" in x]
    check(bool(late) and late[0].startswith("🔴") and "ETA passed" in " ".join(goals.split("late-one", 1)[-1].split("\n")[:3]), "a goal past its ETA but within 2 x stays listed as running, marked past ETA", late)
    check(subject == "📊 [toyrepo] %s · 1 need you · 3 moving · 1 merged today" % HOUR, "the subject counts the NEEDS YOU rows and the running goals in time (a goal past its ETA is not moving)", subject)

    # --- done line 3: another machine's goal with its machine and worker
    far = goals.split("far-goal", 1)[-1].split("\n")[:3]
    check("far-goal" in goals and "mac-fixture · session far-worker" in " ".join(far), "a goal running on another machine shows that machine and its worker", far)

    # --- done line 4: the same sources give the same bytes, and the body is pinned
    again = summary()[1]
    PINNED = """📊 4 running, 2 waiting on you, 1 queued
   Mac: pool 9 free, 1 busy · RAM 1.0 GB

🔥 CRITICAL PATH
2 tasks: 1 The flag task -> 2 Second task

⚠️ NEEDS YOU
🔥1 v1.1.0 · The flag task · live-one: keep the old flag?
  Type in w-live-one: keep
   toyrepo · blocks 2 · ⏱️ —

🔗 WHAT BLOCKS WHAT
- 1 The flag task
  blocks 2 Second task

📋 TASKS
v1.1.0 · ░░░░░░░░░░ 0%
🔥1 1. The flag task — Gives a flag
   toyrepo · 0/2 ░░░░░░░░░░ 0% · by — · blocks 2 · 🟢
🔥2 2. Second task — Gives two
   toyrepo · 0/1 ░░░░░░░░░░ 0% · by 1 · blocks — · 🟢

🎯 GOALS
🟢 far-goal
   toyrepo · mac-fixture · session far-worker · review
   ▓▓▓▓▓░░░░░ 50% · ETA 120m
🔴 Goal late-one (late-one)
   toyrepo · pc-fixture · session w-late-one · build
   ▓▓▓▓░░░░░░ 38% · 60m, ETA passed
🟢 Goal live-one (live-one)
   toyrepo · pc-fixture · session w-live-one · build
   ▓▓▓▓░░░░░░ 38% · ETA 100m
🟢 Goal noeta-one (noeta-one)
   toyrepo · pc-fixture · session w-noeta-one · build
   ▓▓▓▓░░░░░░ 38% · —
not running: closed-one (closed), over-one (over 2 x ETA),
  paused-one (paused), quiet-one (silent), stopped-one
  (stopped)

✅ MERGED TODAY
#6001 merged-one — — · toyrepo

❓ UNKNOWN RIGHT NOW
- (none)

🗣️ TODAY YOU ASKED FOR
- Today: unknown here (the owner records sit on the
  operation machine)

⏰ MISSED AND SLIPPED
not yet from a live source (later goal)

🗓️ LATER (v1.2.0)
(none)

🚧 NO TASK NUMBER YET
- far-goal

📦 RELEASES AND COMING UP
not yet from a live source (later goal)

— toyrepo operation · next hourly at {NEXT}
"""
    check(body == again and bool(body), "the full plain-text body is byte-identical across two runs on the same sources")
    got = body.replace("next hourly at %s" % NEXT, "next hourly at {NEXT}")
    check(got == PINNED, "the full plain-text body equals the pinned fixture body (compared as text, LF endings)", got)

    # --- done line 5: an unreadable source says so by name, never an old copy
    s5, b5, _ = summary(LOOP_OWNER_ITEMS=None)
    check(sec(b5, "⚠️ NEEDS YOU") == "the owner's open-items file is not readable here" and "keep the old flag" not in b5 and " 0 need you" in s5,
          "with LOOP_OWNER_ITEMS unset, NEEDS YOU says the owner's open-items file is not readable here, by name", sec(b5, "⚠️ NEEDS YOU"))
    check(sec(summary(LOOP_OWNER_ITEMS=os.path.join(tmp, "no-such-file.txt"))[1], "⚠️ NEEDS YOU") == "the owner's open-items file is not readable here",
          "an owner-items file that does not read prints the same named line")
    write(os.path.join(tmp, "empty-items.txt"), "")
    check(sec(summary(LOOP_OWNER_ITEMS=os.path.join(tmp, "empty-items.txt"))[1], "⚠️ NEEDS YOU") == "(none)", "an empty owner-items file prints (none)")
    tdir = os.path.join(root, ".loop", "tasks")
    os.rename(tdir, tdir + ".keep")
    write(tdir, "not a folder\n")
    b6 = summary()[1]
    os.remove(tdir)
    os.rename(tdir + ".keep", tdir)
    check(all(sec(b6, h) == "the task table is not readable here" for h in ("📋 TASKS", "🔗 WHAT BLOCKS WHAT", "🔥 CRITICAL PATH")) and "Gives a flag" not in b6,
          "an unreadable task table names itself under tasks, what blocks what and the critical path", [sec(b6, h) for h in ("📋 TASKS", "🔗 WHAT BLOCKS WHAT")])
    os.rename(runs, runs + ".keep")
    write(runs, "not a folder\n")
    b7 = summary()[1]
    os.remove(runs)
    os.rename(runs + ".keep", runs)
    g7 = one(sec(b7, "🎯 GOALS"))
    check("this machine's run records are not readable here" in g7 and "live-one" not in g7 and "far-goal" in g7, "unreadable run records are named under goals, and no old local goal is shown", g7)
    snap(T - 4 * H, FAR)
    g8 = one(sec(summary()[1], "🎯 GOALS"))
    snap(T - 300, [{k: v for k, v in g.items() if k not in ("worker", "eta", "spent", "last")} for g in FAR])
    g9 = one(sec(summary()[1], "🎯 GOALS"))
    snap(T - 300, FAR)
    check("mac-fixture's records are not readable here (snapshot older than 3h)" in g8 and "far-goal" not in g8, "a snapshot older than its limit names its machine unreadable and shows none of its goals", g8)
    check("mac-fixture's records are not readable here (old snapshot)" in g9 and "far-goal" not in g9, "a snapshot from a machine on old code, without the new fields, names that machine unreadable", g9)
    g10 = one(sec(summary(LOOP_FLOW=flow_tick)[1], "🎯 GOALS"))
    check("other machines' records not readable here (sync off or no answer)" in g10 and "far-goal" not in g10 and "live-one" in g10, "with machine_sync off GOALS prints the fixed line for the other machines", g10)
    ghstub(None, 1)
    b11 = summary()[1]
    ghstub(PRS)
    g11 = one(sec(b11, "🎯 GOALS"))
    check(sec(b11, "✅ MERGED TODAY") == "(not read: gh did not answer)" and "live-one" in g11 and "closed-one" in g11 and "gh did not answer" in (sec(b11, "❓ UNKNOWN RIGHT NOW") or ""),
          "when gh does not answer, merged today says so, no goal is dropped and the unknown line names gh", b11)

    # --- done lines 5 and 6 through the real tick: no 'nothing changed' over an error; the scan and hold
    troot = make_repo("tickrepo", "1. Tick task | Gives ticks | v1.1.0\n", {"task-1": "# Tick task\n\n- Feature: X\n- Release: v1.1.0\n- Source: s\n"})
    titems = os.path.join(tmp, "tick-items.txt")
    write(titems, "1. tickrepo v1.1.0 · Tick task · tick-goal: go on? Type in w-tick: yes\n")
    ghstub([])

    def tick(at, **over):
        env = dict(ENV, LOOP_FLOW=flow_tick, LOOP_OWNER_ITEMS=titems)
        for k, v in over.items():
            env.pop(k, None) if v is None else env.__setitem__(k, v)
        before = len(posts)
        done = subprocess.run([sys.executable, HOURLY, "tick", "--root", troot, "--now", str(at), "--test-mail-env", env_file], input=CHECKIN.encode("utf-8"), cwd=troot, env=env, capture_output=True)
        return posts[before:], done.stdout.decode("utf-8", "replace") + done.stderr.decode("utf-8", "replace")

    B = T + 10 * H
    p1, o1 = tick(B, LOOP_OWNER_ITEMS=None)
    p2, o2 = tick(B + H, LOOP_OWNER_ITEMS=None)
    check(len(p1) == 1 and len(p2) == 1 and "nothing changed" not in p2[0]["subject"] and "the owner's open-items file is not readable here" in p2[0]["text"],
          "a section with an error line is mailed in full in the first and the second consecutive hour: no 'nothing changed' over it", (p1[:1], p2[:1], o1[-400:], o2[-400:]))
    p3, _ = tick(B + 2 * H)
    p4, o4 = tick(B + 3 * H)
    check(len(p3) == 1 and len(p4) == 1 and p4[0]["subject"].endswith("· nothing changed"), "with every source read, an unchanged hour is still the one 'nothing changed' line", (p4[:1], o4[-400:]))
    write(names, "zorblax\n")
    write(titems, "1. tickrepo v1.1.0 · Tick task · tick-goal: is zorblax ready? Type in w-tick: yes\n")
    p5, o5 = tick(B + 4 * H)
    check(len(p5) == 1 and "zorblax" not in json.dumps(p5) and p5[0]["text"].startswith("Hourly summary held: read the check-in in the operation session."),
          "a private name planted in an owner item is held: only the bare held line is sent", (p5[:1], o5[-400:]))
    write(names, "# no names\n")
    write(titems, "1. tickrepo v1.1.0 · Tick task · tick-goal: see /Us" + "ers/someone/notes.txt? Type in w-tick: yes\n")
    p6, _ = tick(B + 5 * H)
    check(len(p6) == 1 and ("/Us" + "ers/") not in json.dumps(p6) and "held" in p6[0]["text"], "a home path planted in an owner item is held", p6[:1])
    lines = open(HOURLY, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    PINNED_LINES = [
        'HELD = "Hourly summary held: read the check-in in the operation session."',
        'if lk in sent or (state.get("failed") or {}).get("bucket") == bucket and state["failed"].get("tries", 0) >= 2:',
        'places = gate.outgoing_refusal(dict(units, subject=subject, body=body, page=html, attachment=attach, attachment_text=plain(attach)))  # one unit per section: the refusal names the place, never the word',
        'if places or leak(" ".join((subject, body, html, attach, plain(attach))), values, root):',
        'notify.say("hourly email held: the private scan refused %s" % (places or "a path, token or secret value"))',
        'subject, body, full, attach = "Hourly summary held", HELD + "\\n", False, ""',
        'if gate.outgoing_refusal({"subject": subject, "body": body, "page": html, "attachment": "", "attachment_text": ""}):',
        'cmd = [sys.executable, os.path.join(HERE, "page.py"), "one", "--root", root, "--file", name, "--sha", page.sha(data), "--to-sha", page.sha(to), "--lkey", lk, "--ans", "ans:hourly-never"]',
        'done = subprocess.run(cmd, capture_output=True, text=True, timeout=float(os.environ.get("LOOP_HOURLY_KILL") or KILL))',
        's["failed"] = {"bucket": bucket, "tries": fail.get("tries", 0) + 1, "reason": re.sub(r"\\W", "", result)[:12]}  # BR-MISSED: retried once, then left',
    ]
    stripped = [x.strip() for x in lines]
    g5 = [x for x in stripped if x.startswith('if full and state.get("hash") == digest and not missed')]
    check(all(p in stripped for p in PINNED_LINES) and len(lines) == 135 and len(g5) == 1 and "errs" in g5[0],
          "hourly.py's scan, hold, send and retry lines are unchanged by their content, and the one G5 line is the only change", [p for p in PINNED_LINES if p not in stripped] + g5 + [len(lines)])

server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
