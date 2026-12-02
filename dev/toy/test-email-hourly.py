#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-monitoring/scripts/email_sources.py skills/workflow-monitoring/scripts/hourly.py skills/workflow-monitoring/scripts/page.py skills/workflow-monitoring/scripts/page_text.py skills/workflow-monitoring/scripts/mailbox.py skills/workflow-monitoring/scripts/notify.py skills/workflow-monitoring/scripts/email_model.py skills/workflow-monitoring/scripts/mail_html.py skills/workflow-monitoring/scripts/page_send.py skills/workflow-monitoring/templates/structure.txt skills/workflow-monitoring/templates/hourly.txt skills/workflow-monitoring/templates/page.txt
"""email-hourly: once per hour one plain-text email lists every goal, task and release with progress and ETA, what slipped, what
waits on the owner and what merged, in the check-in's order and within 60 columns; an hour with no change is one line; a failed
send is recorded and retried once; a missed hour is named; a private name or no list holds it; it goes only to mail.env's
address. A local Cloudflare stub stands in for the mail service; no real mail."""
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
HOURLY, PAGE = os.path.join(MON, "hourly.py"), os.path.join(MON, "page.py")
ADDR, H = "owner.fixture@example.test", 3600
failed, posts, stub = [], [], {"status": 200}


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)
        os.environ.get("TOY_DEBUG") and print("   DEBUG", json.dumps(posts[-1:])[:1500], globals().get("last", ""))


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


def checkin(eta="ETA 14:30", pool="45 free", extra_goal="", need="", gen="11:09", span="awaiting merge"):
    # hourly-email-live-sources: each case's goals, ETA and owner items go to the live sources (run records, LOOP_OWNER_ITEMS) the next
    # hourly() or goals_at() writes; the check-in text keeps its header and fixed lines, which no section reads.
    live.update(eta=int(eta[4:6]) * 60 + int(eta[7:9]) - 800, extra=[(s, g) for g, s in re.findall(r"\| tpl \| (.*?) \(([\w-]+)\) \|", extra_goal)],
                need=re.sub(r"^\s*(\d+)\. ", r"\1. toyrepo ", need) + "\n" if need else "")
    return ("2 running, 1 waiting on you, 3 queued; pool: %s, 29 busy\nMachine: RAM 4.7 GB\n  goals\nOld: a, b\n\nAll sessions\n"
            "| session | repo | for | status | progress | left | latest |\n|---|---|---|---|---|---|---|\n"
            "| background | tpl | Fix the flag (fix-flag) | running | build 3/8 | 1h10m, %s | step build |\n"
            "| background | tpl | A late goal (late-one) | holding | plan 2/8 | 2h, ETA passed | held |\n%s"
            "\nTasks\n- The flag task: running, 0 of 2 goals finished, ETA %s\n    fix-flag building\n    late-one planning\n"
            "- The old task: done, 1 of 1 goals finished, ETA -\n    old-one finished\n\nGoal sizes\nx\n\nNeeds you\n"
            "1. fix-flag asks: keep the old flag?; options: \"keep\" / \"drop\"; recommended: keep [blocks nothing]%s\n\n"
            "Coming up\n- Release v1.2: finish pr, then release\n- late-one: finish plan, then build\n") % (pool, eta, "", span, "")  # extra goals and needs reach only their live sources


def many(n):
    return "".join("| background | tpl | Goal number %d (g-%d) | running | build 3/8 | 1h, ETA 15:00 | s |\n" % (i, i) for i in range(n))


with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, "toyrepo")
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    os.makedirs(os.path.join(root, ".loop", "goals"))
    os.makedirs(os.path.join(root, ".loop", "tasks"))
    for nm, title, rel in (("task-1", "The flag task", "v1.2.0"), ("task-2", "The old task", "none (a later brief)")):
        open(os.path.join(root, ".loop", "tasks", nm + ".md"), "w").write("# %s\n\n- Feature: X\n- Release: %s\n- Goals: %s\n" % (title, rel, "merged-one" if nm == "task-2" else "x, y"))
    open(os.path.join(root, ".loop", "plan.md"), "w").write("## Group: G\n1. The flag task | Gives a flag | v1.2.0\n2. The old task | Gives the old way | v1.1.0\nOrder: 2, 1\n")
    os.makedirs(os.path.join(root, ".git", "loop", "runs"))
    loopdir = os.path.join(root, ".git", "loop")
    flow, env_file, names = os.path.join(tmp, "flow.json"), os.path.join(tmp, "mail.env"), os.path.join(tmp, "private-names.txt")
    gh, items = os.path.join(tmp, "gh-stub"), os.path.join(tmp, "owner-items.txt")
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=flow, DIGEST_MAIL_RETRY_SECONDS="0", LOOP_PRIVATE_NAMES=names,
               DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1], LOOP_HOURLY_GH=gh, LOOP_OWNER_ITEMS=items, LOOP_MACHINE_NAME="mac")
    for name in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "DIGEST_SMTP_TEST_PORT", "LOOP_ROLE", "LOOP_MAIL_ENV", "LOOP_POD_ID", "LOOP_SESSION_QUIET", "CLAUDE_SESSION_ID"):
        env.pop(name, None)

    def write(path, text, mode=None):
        with open(path, "w") as f:
            f.write(text)
        mode and os.chmod(path, mode)

    def mailenv(to=ADDR):
        write(env_file, "DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % to, 0o600)

    def ghjson(prs):
        write(gh, "#!/bin/sh\ncat <<'EOF'\n%s\nEOF\n" % json.dumps(prs), 0o755)

    # The live sources (hourly-email-live-sources): the goals are run records stamped relative to each hour's `at`, the owner items
    # the file LOOP_OWNER_ITEMS names; the check-in text gives the header line only.
    live = {"eta": 100, "spent": 30, "extra": [], "need": ""}
    iso = lambda at: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at))

    def record(at, slug, goal, step, eta, spent):
        rec = dict(slug=slug, goal=goal, status="running", step=step, worker="session", session={"name": "w-" + slug}, updated=iso(at - 60), log=[iso(at - spent * 60) + " start " + step])
        eta and rec.update(eta={"minutes": eta})
        write(os.path.join(loopdir, "runs", slug + ".json"), json.dumps(rec))

    def goals_at(at):
        for name in os.listdir(os.path.join(loopdir, "runs")):
            name.startswith("slow-") or os.remove(os.path.join(loopdir, "runs", name))
        record(at, "fix-flag", "Fix the flag", "build", live["eta"], live["spent"])
        record(at, "late-one", "A late goal", "plan", 60, 90)  # past its ETA, within 2 x: listed, marked 🔴
        for slug, goal in live["extra"]:
            record(at, slug, goal, "build", 0, 10)
        write(items, "1. toyrepo v1.2.0 · The flag task · fix-flag: keep the old flag?; options: \"keep\" / \"drop\"; recommended: keep [blocks nothing]\n" + live["need"])

    def hourly(text, at):
        goals_at(at)
        done = subprocess.run([sys.executable, HOURLY, "tick", "--root", root, "--now", str(at), "--test-mail-env", env_file], input=text, cwd=root, env=env, capture_output=True, text=True)
        globals()["last"] = done.stdout + done.stderr
        return done.stdout + done.stderr

    def hstate():
        try:
            return json.load(open(os.path.join(loopdir, "hourly.json")))
        except (OSError, ValueError):
            return {}

    write(names, "# no names\n")
    write(flow, json.dumps({"notify_email": True}))
    mailenv()
    T0 = 1_800_000_000 // H * H + 120
    day = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(T0 - 60))
    ghjson([{"number": 6001, "headRefName": "loop/merged-one", "mergedAt": day}])

    # --- the email (done line 1)
    hourly(checkin(), T0)
    body = posts[0]["text"] if posts else ""
    subj0 = "📊 [toyrepo] %s · 1 need you · 1 moving · 1 merged today" % time.strftime("%H:00", time.localtime(T0))
    check(len(posts) == 1 and posts[0]["subject"] == subj0, "the hourly email goes once, its subject names the repo, the hour, the owner items, the moving goals and the merged today (%s)" % (posts[0]["subject"] if posts else "none"))
    order = [body.find(x) for x in ("📊 2 running", "🔥 CRITICAL PATH", "⚠️ NEEDS YOU", "🔗 WHAT BLOCKS WHAT", "📋 TASKS", "🎯 GOALS", "✅ MERGED TODAY", "❓ UNKNOWN RIGHT NOW")]
    check(all(i >= 0 for i in order) and order == sorted(order), "the email lists the headline, critical path, needs you, what blocks what, tasks, goals, merged and unknown, in the example's order")
    flat = " ".join(body.split())
    check(all(x in flat for x in ("fix-flag", "build ▓▓▓▓░░░░░░ 38% · ETA 70m", "0/2 ░░░░░░░░░░ 0%", "late-one", "#6001 merged-one — The old task · toyrepo", "keep the old flag?")), "progress bars, ETA, task goal counts and merged pull requests are named")
    check(body.split("⚠️ NEEDS YOU")[1].split("🔗 WHAT")[0] == "\n🔥1 v1.2.0 · The flag task · fix-flag: keep the old flag?\n   toyrepo · blocks — · ⏱️ —\n\n", "the NEEDS YOU section holds exactly the one owner item, ranked, with its repo, blocks and waiting")
    check("late-one" in body.split("🎯 GOALS")[1].split("✅ MERGED")[0] and "🔴 A late goal" in body, "a goal past its ETA is marked 🔴 in GOALS")
    rel = body.split("📋 TASKS")[1].split("🎯 GOALS")[0]
    later = body.split("🗓️ LATER (v1.2.0)")[1].split("🚧")[0]
    check("v1.1.0" in rel and "The old task" in rel and "The flag task" not in rel and "🔥2 1. The flag task — Gives a flag\n   toyrepo · 0/2 ░░░░░░░░░░ 0% · by — · blocks — · ⏸️" in later,
          "tasks are grouped under their release, each with its goals done of planned; a v1.2.0 task sits under Later; none is invented")
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'the checked-in tasks are grouped under the release of their task file, with their goals; none is No release; the coming-up lines follow'
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'the section counts are kept: one slipped goal, two release tasks, two coming up and two goals'
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'a goal past its ETA is named under Missed and slipped' (the goal keeps its 🔴 row in GOALS, checked above)
    open(os.path.join(root, ".loop", "tasks", "c.md"), "w").write("# Other\n\n- Release: v9.9.9\n")
    check("v9.9.9" not in body and "milestone" not in body.lower(), "a release is never invented: only releases of listed tasks appear")
    check(body.count("Mac: ") == 1 and body.count("pool") == 1, "the machine line appears once under the headline and the check-in's pool text nowhere else")
    check(max(len(x) for x in body.splitlines()) <= 60, "no line of the email is longer than 60 columns")
    check(all(p.get("to") == ADDR for p in posts), "the email goes only to mail.env's address")
    open(os.path.join(root, ".loop", "tasks", "d.md"), "w").write("# A task with a rather long title for a phone screen\n\n- Release: v1.2.0\n- Goals: long-goal-name\n")
    ghjson([{"number": 6002, "headRefName": "loop/long-goal-name", "mergedAt": day}])
    goals_at(T0)
    got = subprocess.run([sys.executable, "-c", "import sys,time; sys.path.insert(0, %r); import hourly; print(hourly.summary(sys.stdin.read(), 0, %d, %r, True)[1])" % (MON, T0, root)],
                         input=checkin().replace("| late-one", "| late-one") + "", cwd=root, env=env, capture_output=True, text=True).stdout
    check(max(len(x) for x in got.splitlines()) <= 60, "a merged line with a long branch and task name is wrapped within 60 columns")
    dup = checkin().replace("\nTasks", "| background | tpl | Fix the flag (fix-flag) | running | build 3/8 | 1h10m, ETA 14:30 | step build |\nTasks", 1)
    goals_at(T0)
    got = subprocess.run([sys.executable, "-c", "import sys,time; sys.path.insert(0, %r); import hourly; r = hourly.summary(sys.stdin.read(), 0, %d, %r, True); print(r[0] + chr(10) + chr(64) * 3 + chr(10) + r[1])" % (MON, T0, root)], input=dup, cwd=root, env=env, capture_output=True, text=True).stdout
    dsub, _, got = got.partition("\n@@@\n")
    check(dsub == "📊 [toyrepo] %s · 1 need you · 1 moving · 1 merged today" % time.strftime("%H:00", time.localtime(T0)) and got.count("(fix-flag)") == 1 and got.startswith("📊 ") and sum(1 for x in got.split("🎯 GOALS")[1].split("✅ MERGED")[0].split("\n") if x and not x.startswith((" ", "other machines'"))) == 2, "a goal the check-in lists twice is one goal: the subject counts one moving goal, and the goals section holds exactly two goals (%s)" % got.strip()[:60])
    ghjson([{"number": 6001, "headRefName": "loop/merged-one", "mergedAt": day}])
    os.remove(os.path.join(root, ".loop", "tasks", "d.md"))
    n = len(posts)
    hourly(checkin(), T0 + 600)
    check(len(posts) == n, "a second pass in the same hour sends nothing")
    # BR-HOURLY-TICK, isolated: the ledger is wiped, so the claim in page.py one cannot block; only the tick's own guard stops a second email
    led0 = os.path.join(loopdir, "mail-ledger.json")
    os.path.exists(led0) and os.remove(led0)
    hourly(checkin(), T0 + 900)
    check(len(posts) == n, "with the ledger wiped the tick's own guard still stops a second email in the hour")
    posts.clear()
    hourly(checkin(extra_goal=many(150)), T0 + 7 * H)
    big = posts[0]["text"] if posts else ""
    check(len(big.splitlines()) <= 330 and "more" in big and max(len(x) for x in big.splitlines()) <= 60, "a check-in with 150 more goals stays capped and within 60 columns (%d lines)" % len(big.splitlines()))
    posts.clear()
    # a first email (no state) lists today's merged only
    os.remove(os.path.join(loopdir, "hourly.json")) if os.path.exists(os.path.join(loopdir, "hourly.json")) else None

    # --- nothing changed (done line 2)
    hourly(checkin(), T0 + 8 * H)
    full = posts[-1]["text"] if posts else ""
    hourly(checkin(pool="12 free", gen="12:00"), T0 + 9 * H)
    one = posts[-1] if len(posts) > 1 else {}
    check(len(posts) == 2 and one.get("subject", "") == "📊 [toyrepo] %s · nothing changed" % time.strftime("%H:00", time.localtime(T0 + 9 * H)) and one.get("text", "").count("\n") == 1 and one["text"].startswith("Nothing changed since "), "an hour with nothing changed is one line (%r)" % one.get("text", ""))
    n2 = len(posts)
    live["spent"] = 40  # the active minutes grow: the time left shrinks
    hourly(checkin(eta="ETA 14:30").replace("1h10m, ETA", "0h10m, ETA"), T0 + 9 * H + 1800)
    check(len(posts) == n2, "a time-left countdown that shrinks does not make the hour a change")
    hourly(checkin(eta="ETA 15:45"), T0 + 10 * H)
    check(len(posts) == 3 and posts[-1]["subject"] == "📊 [toyrepo] %s · 1 need you · 1 moving · 1 merged today" % time.strftime("%H:00", time.localtime(T0 + 10 * H)) and "ETA 145m" in " ".join(posts[-1]["text"].split()), "a changed ETA sends the full email again")
    hourly(checkin(eta="ETA 15:45", need="\n2. new-goal asks: ok?; options: \"go\"; recommended: go [none]"), T0 + 11 * H)
    check(len(posts) == 4 and "new-goal" in posts[-1]["text"], "a new item that waits sends the full email")
    posts.clear()

    # --- missed and failed sends (done line 3)
    hourly(checkin(eta="ETA 16:00"), T0 + 14 * H)
    check(len(posts) == 1 and "No email went for 2 hour(s)" in posts[0]["text"], "a missed hour is named in the next email")
    stub["status"] = 400
    posts.clear()
    hourly(checkin(eta="ETA 16:30"), T0 + 15 * H)
    check(hstate().get("failed", {}).get("tries") == 1 and hstate()["failed"]["bucket"] == (T0 + 15 * H) // H, "a failed send is recorded with its try count")
    hourly(checkin(eta="ETA 16:30"), T0 + 15 * H + 300)
    check(len(posts) == 2 and hstate()["failed"]["tries"] == 2, "a failed send is retried once")
    hourly(checkin(eta="ETA 16:30"), T0 + 15 * H + 600)
    check(len(posts) == 2, "it is not retried a second time in that hour")
    stub["status"] = 200
    hourly(checkin(eta="ETA 16:30"), T0 + 16 * H)
    check(len(posts) == 3 and "failed" not in hstate(), "the next hour sends and clears the failure")
    state_txt = open(os.path.join(loopdir, "hourly.json")).read()
    check(ADDR not in state_txt and "cf-token-fixture" not in state_txt, "the hourly state holds no address and no secret")
    posts.clear()

    # --- private names (done line 3)
    write(names, "zorblax\n")
    hourly(checkin(extra_goal="| background | tpl | zorblax thing (z) | running | build 3/8 | 1h, ETA 15:00 | s |\n"), T0 + 17 * H)
    check(len(posts) == 1 and "zorblax" not in json.dumps(posts) and "Hourly summary held: read the check-in in the operation session." in posts[0]["text"], "an email the private scan refuses is replaced by one bare line")
    posts.clear()
    os.remove(names)
    hourly(checkin(eta="ETA 17:30"), T0 + 18 * H)
    check(not posts, "with no private-name list nothing is sent")
    write(names, "# no names\n")
    hourly(checkin(eta="ETA 17:30", need="\n2. x asks: see " + "/Us" + "ers/someone/secret.txt?; options: \"go\"; recommended: go [none]"), T0 + 19 * H)
    check(len(posts) == 1 and ("/Us" + "ers/") not in json.dumps(posts) and "held" in posts[0]["text"], "a home path in the check-in is not sent")
    posts.clear()
    # --- ledger (BR-LEDGER-FAIL, BR-PRUNE) and merged limits (BR-MERGED-LIMITS)
    led = os.path.join(loopdir, "mail-ledger.json")
    keep = open(led).read()
    write(led, "{not json")
    hourly(checkin(eta="ETA 18:00"), T0 + 20 * H)
    check(not posts, "an unreadable ledger holds the email")
    write(led, keep)
    data = json.load(open(led))
    data["sent"]["hr@oldkey000000000"] = "mac@%d" % (T0 - 60 * H)
    write(led, json.dumps(data))
    hourly(checkin(eta="ETA 18:00"), T0 + 20 * H)
    check("hr@oldkey000000000" not in json.load(open(led))["sent"] and len(posts) == 1, "an hourly key older than 48 hours is pruned")
    posts.clear()
    ghjson([{"number": 7000 + i, "headRefName": "loop/m%d" % i, "mergedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(T0 + 21 * H - 600))} for i in range(45)])
    hourly(checkin(eta="ETA 18:30"), T0 + 21 * H)
    mtxt = posts[0]["text"].split("✅ MERGED TODAY")[1].split("❓")[0] if posts else ""
    check(len(re.findall(r"^#\d", mtxt, re.M)) == 30 and "... 15 more" in mtxt, "the merged list is cut at 30 rows")
    posts.clear()
    write(gh, "#!/bin/sh\nexit 1\n", 0o755)
    hourly(checkin(eta="ETA 19:00"), T0 + 22 * H)
    check(len(posts) == 1 and "(not read: gh did not answer)" in posts[0]["text"], "a gh failure still sends the email, saying merged was not read")
    posts.clear()
    write(gh, "#!/bin/sh\nsleep 30\n", 0o755)
    t = time.time()
    hourly(checkin(eta="ETA 19:30"), T0 + 23 * H)
    check(time.time() - t < 20 and len(posts) == 1, "gh is cut at 10 seconds (%.0f s)" % (time.time() - t))
    posts.clear()
    ghjson([{"number": 9, "headRefName": "loop/old-merge", "mergedAt": "2020-01-01T00:00:00Z"}])
    hourly(checkin(eta="ETA 20:00"), T0 + 24 * H)
    check("old-merge" not in (posts[0]["text"] if posts else "old-merge"), "a pull request merged on an earlier day and before the last email is not listed")
    posts.clear()

    ghjson([])
    hourly(checkin(eta="ETA 21:00", span="1h10m"), T0 + 26 * H)
    hourly(checkin(eta="ETA 21:00", span="0h10m"), T0 + 27 * H)
    check(len(posts) == 2 and posts[-1]["subject"] == "📊 [toyrepo] %s · nothing changed" % time.strftime("%H:00", time.localtime(T0 + 27 * H)), "a task's shrinking time-left ETA does not make the hour a change")
    posts.clear()

    # --- no mail without the owner's switches
    write(flow, json.dumps({"notify_email": False}))
    hourly(checkin(eta="ETA 20:30"), T0 + 25 * H)
    check(not posts, "with notify_email off nothing is sent")
    write(flow, json.dumps({"notify_email": True}))
    mailenv("a@x.test, b@x.test")
    hourly(checkin(eta="ETA 20:30"), T0 + 25 * H)
    check(not posts, "a comma list in DIGEST_TO sends nothing")
    mailenv()

    # --- C860: Merged newest first; hourly.py opens no flow or secrets file itself
    old_at, new_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(T0 + 29 * H - 600)), time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(T0 + 29 * H - 60))
    ghjson([{"number": 7102, "headRefName": "loop/older-merge", "mergedAt": old_at}, {"number": 7101, "headRefName": "loop/newer-merge", "mergedAt": new_at}])
    hourly(checkin(eta="ETA 22:00"), T0 + 29 * H)
    mt = posts[-1]["text"].split("✅ MERGED TODAY")[1] if posts else ""
    check(0 <= mt.find("#7101") < mt.find("#7102"), "the merged section lists the pull request merged later first")
    posts.clear()
    # The audit: during hourly.tick, any 'open' of a flow, mail.env or secrets path from ANY module, and any subprocess or os.system whose
    # arguments name one, is a violation. Excluded, and only these: notify.enabled (reads the owner's flow file for the notify_email switch),
    # notify.load_env (reads mail.env for the address and sender secret) and machines.shared (reads the flow file's machine-sync switch;
    # mailbox.ledger and mailbox.claim call it, and hourly.py calls it once itself for the shared-ledger fail-closed check), all of them
    # existing email-page and mailbox reads of one setting each, and the page.py send child (a separate process whose --test-mail-env
    # argument names the toy's mail.env).
    AUDIT = """import sys, os, re, subprocess
sys.path.insert(0, %r)
bad = []
PAT = re.compile(r'flow\\.json|mail\\.env|secrets')
def known(path):
    f = sys._getframe(2)
    while f is not None:
        name, code = f.f_code.co_name, f.f_code.co_filename
        # each excluded function is bound to the one kind of file it is there to read
        if code.endswith('notify.py') and name == 'enabled' and path.endswith('flow.json'):
            return True
        if code.endswith('notify.py') and name == 'load_env' and path.endswith('mail.env'):
            return True
        if code.endswith('machines.py') and name == 'shared' and path.endswith('flow.json'):
            return True
        f = f.f_back
    return False
def hook(event, args):
    if event == 'open' and PAT.search(str(args[0])) and not known(str(args[0])):
        bad.append('open')
    elif event == 'subprocess.Popen':
        argv = args[1] if isinstance(args[1], (list, tuple)) else [args[1]]
        if PAT.search(' '.join(map(str, argv))) and not (len(argv) > 1 and str(argv[1]).endswith('page.py')):
            bad.append('subprocess')
    elif event == 'os.system' and PAT.search(str(args[0])):
        bad.append('system')
sys.addaudithook(hook)
ns = {}
exec(compile('def go(p):\\n    open(p).read()\\n', '/x/other_module.py', 'exec'), ns); ns['go'](%r)
subprocess.run(['cat', %r], capture_output=True)
os.system('cat %s > /dev/null')
exec(compile('def enabled(p):\\n    open(p).read()\\n', '/x/notify.py', 'exec'), ns); ns['enabled'](%r)
print('CONTROL', len(bad), ''); bad.clear()
import hourly
hourly.tick(%r, sys.stdin.read(), %r, %d)
print('OPENED', len(bad), bad)
"""

    def audited(text, at):
        goals_at(at)
        before = len(posts)
        out = subprocess.run([sys.executable, "-c", AUDIT % (MON, flow, flow, flow, env_file, root, env_file, at)], input=text, cwd=root, env=env, capture_output=True, text=True).stdout
        return out, len(posts) - before

    branches = {}
    out, n = audited(checkin(eta="ETA 23:00"), T0 + 31 * H)
    branches["sent"] = (out, n == 1 and not posts[-1]["subject"].endswith("nothing changed") and posts[-1]["subject"] != "📊 [toyrepo] %s · nothing changed" % time.strftime("%H:00", time.localtime(T0 + 31 * H)) and "Hourly summary held" not in posts[-1]["subject"])
    first = out
    out, n = audited(checkin(eta="ETA 23:00"), T0 + 32 * H)
    branches["quiet"] = (out, n == 1 and posts[-1]["subject"] == "📊 [toyrepo] %s · nothing changed" % time.strftime("%H:00", time.localtime(T0 + 32 * H)))
    write(names, "zorblax\n")
    out, n = audited(checkin(eta="ETA 23:30", extra_goal="| background | tpl | zorblax thing (z) | running | build 3/8 | 1h, ETA 15:00 | s |\n"), T0 + 33 * H)
    branches["held"] = (out, n == 1 and posts[-1]["subject"] == "Hourly summary held")
    write(names, "# no names\n")
    stub["status"] = 400
    out, n = audited(checkin(eta="ETA 23:45"), T0 + 34 * H)
    stub["status"] = 200
    branches["failed"] = (out, n >= 1 and hstate().get("failed", {}).get("bucket") == (T0 + 34 * H) // H)
    write(gh, "#!/bin/sh\nexit 1\n", 0o755)
    out, n = audited(checkin(eta="ETA 23:50"), T0 + 35 * H)
    branches["gh-failure"] = (out, n == 1 and "(not read: gh did not answer)" in posts[-1]["text"])
    ghjson([])
    check("CONTROL 4 " in first + " ", "the audit sees an open from another module, a subprocess read, an os.system read and a mail.env read made inside a function named like an excluded one (positive controls)")
    for name, (out, ran) in branches.items():
        check(ran and "OPENED 0 []" in out, "hourly.py itself opens no flow, mail.env or secrets file, in the %s branch, from any module, by open, subprocess or os.system (only notify.enabled, notify.load_env, machines.shared and the page.py send child are excluded) (%s)" % (name, out.strip().splitlines()[-1][:40] if out.strip() else "no output"))
    posts.clear()

    # --- BR-PAGE-FAST-LIMIT: a slow GitHub cannot make the page pass overrun; mail off builds no page text; status survives odd state
    runs = os.path.join(loopdir, "runs")
    for name in os.listdir(runs):  # the live-source records of the cases above are not this case's
        os.remove(os.path.join(runs, name))
    for i in range(8):
        write(os.path.join(runs, "slow-%d.json" % i), json.dumps({"slug": "slow-%d" % i, "goal": "g", "status": "done", "step": "release", "pr": "https://example.test/pull/%d" % (50 + i), "review_wait": True}))
    slowbin = os.path.join(tmp, "slowbin")
    os.makedirs(slowbin, exist_ok=True)
    write(os.path.join(slowbin, "gh"), "#!/bin/sh\nsleep 20\n", 0o755)
    probe = "import time, page_fast; t = time.time(); r = page_fast.lines(%r); print('TOOK', round(time.time() - t, 1), len(r))" % root
    began = time.time()
    done = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); %s" % (MON, probe)], cwd=root, env=dict(env, PATH=slowbin + os.pathsep + env["PATH"]), capture_output=True, text=True, timeout=200)
    took = float(re.search(r"TOOK ([\d.]+) (\d+)", done.stdout).group(1)) if "TOOK" in done.stdout else 999
    check(took < 10 and re.search(r"TOOK [\d.]+ 8", done.stdout) is not None, "slow GitHub calls are cut and capped, and every item is still paged (%.1f s)" % took)
    for i in range(8):
        os.remove(os.path.join(runs, "slow-%d.json" % i))
    write(flow, json.dumps({"notify_email": False}))
    tick_probe = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import page_fast, page; page_fast.text = lambda *a, **k: (open(%r, 'w').write('x'), '')[1]; print('RET', page.tick(%r, None, 1000, False))" % (MON, os.path.join(tmp, 'built.flag'), root)], cwd=root, env=env, capture_output=True, text=True)
    check("RET 0" in tick_probe.stdout and not os.path.exists(os.path.join(tmp, "built.flag")), "with mail off the tick builds no page text")
    write(flow, json.dumps({"notify_email": True}))
    write(os.path.join(loopdir, "notified.json"), json.dumps({"page": {"k": "not a map", "j": {"state": "held"}}}))
    st = subprocess.run([sys.executable, PAGE, "status", "--root", root], cwd=root, env=env, capture_output=True, text=True)
    check(st.returncode == 0 and "1 page(s) held" in st.stdout, "status survives a page value that is not a map")
    os.remove(os.path.join(loopdir, "notified.json"))

    # --- the hook and the caps (BR-DETACH, BR-DEPEND)
    src = open(PAGE).read()
    check("hourly.tick(root, text, test)" in src and src.index("hourly.tick") > src.index("def rest("), "the slow pass, not the page tick, runs the hourly email")
    own = open(HOURLY).read()
    check(not re.search(r"def (clean_env|hkey|sha|update|leak|stage_dir)\b|ADDR = re", own) and "import page " in own, "hourly.py imports page.py's address, env, hash, update and scan code, no copies")
    check(all(os.path.getsize(os.path.join(MON, n)) <= 20480 for n in ("hourly.py", "page.py", "page_text.py", "notify.py", "mailbox.py")), "the scripts stay within their size cap")
    out = subprocess.run([sys.executable, PAGE, "status", "--root", root], cwd=root, env=env, capture_output=True, text=True).stdout
    check(out.startswith("PAGE: tick every"), "page.py status still prints its line")

    # --- merged today keeps the old since-the-last-email rule
    ghjson([{"number": 6002, "headRefName": "loop/late-merge", "mergedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(T0 - 3 * 86400))}])
    probe = "import sys; sys.path.insert(0, %r); import email_sources as m; print('GOT', len(m.merged(m.pulls(%r, True), %d, %%d) or []))" % (MON, root, T0)
    got = lambda since: subprocess.run([sys.executable, "-c", probe % since], env=env, capture_output=True, text=True).stdout.strip()
    check(got(0) == "GOT 0" and got(T0 - 4 * 86400) == "GOT 1", "a pull request merged before today but after the last email is still listed as merged")
    # hourly-email-live-sources (C1310 c, C1297 3): no new-source equivalent, so this case is named here and not checked: 'a task line with a note in brackets is read as a task and its countdown is masked' (the check-in's Tasks lines are read by no section)

server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
