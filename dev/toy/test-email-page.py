#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-monitoring/scripts/page.py skills/workflow-monitoring/scripts/notify.py skills/workflow-monitoring/scripts/notify_gate.py skills/workflow-monitoring/scripts/mailbox.py skills/workflow-health/scripts/mail.py docs/wiki/spec-BOARD.md
"""email-page: an item that waits on the owner is paged as one mail with the goal, task, question, options with a
recommendation, the line to type and its background (at most 5 lines), within one tick; a reminder follows after 2 hours,
at most 3 mails per item, none once answered; the mail goes only to mail.env's address; a page the private scan or a leak
check refuses is replaced by a bare page or held. A local Cloudflare stub stands in for the mail service; no real mail."""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
MON = os.path.join(top, "skills", "workflow-monitoring", "scripts")
PAGE, NOTIFY, MAILBOX = (os.path.join(MON, n) for n in ("page.py", "notify.py", "mailbox.py"))
ADDR = "owner.fixture@example.test"
H = 3600
failed, posts = [], []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


class Stub(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        posts.append(json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}"))
        body = b'{"success": true, "result": {}}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()


def checkin(*items):
    return "1 running, %d waiting on you\n\nNeeds you\n%s\n\nComing up\n- next check-in in 30 minutes\n" % (
        len(items), "\n".join("%d. %s" % (i, t) for i, t in enumerate(items, 1)))


ASK = 'ask-goal asks: keep the old flag?. It is read by two scripts and a test; options: "keep" / "drop"; recommended: keep [blocks nothing]'
ASK2 = 'other-goal asks: use the new table?; options: "yes" / "no"; recommended: yes [blocks nothing]'

with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, "toyrepo")
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    os.makedirs(os.path.join(root, ".loop", "goals"))
    with open(os.path.join(root, ".loop", "config.json"), "w") as f:
        json.dump({"base": "main"}, f)
    with open(os.path.join(root, ".loop", "goals", "ask-goal.md"), "w") as f:
        f.write("# keep or drop the old flag\n\nThe old flag still gates one path.\n")
    os.makedirs(os.path.join(root, ".git", "loop", "runs"))
    flow, env_file = os.path.join(tmp, "flow.json"), os.path.join(tmp, "mail.env")
    state = os.path.join(root, ".git", "loop", "notified.json")
    names = os.path.join(tmp, "private-names.txt")
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=flow, LOOP_MAIL_ENV=env_file, DIGEST_MAIL_RETRY_SECONDS="0",
               DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1], LOOP_PRIVATE_NAMES=names)
    for name in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "DIGEST_SMTP_TEST_PORT", "LOOP_ROLE"):
        env.pop(name, None)

    def write(path, text):
        with open(path, "w") as f:
            f.write(text)

    def flowset(**kw):
        write(flow, json.dumps(dict({"notify_email": True}, **kw)))

    def mailenv():
        write(env_file, "DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % ADDR)
        os.chmod(env_file, 0o600)

    def page(text, at):
        done = subprocess.run([sys.executable, PAGE, "send", "--text-stdin", "--now", str(at)], input=text, cwd=root, env=env, capture_output=True, text=True)
        return done.stdout + done.stderr

    write(names, "# no names\n")
    mailenv()
    flowset()
    T0 = 1_800_000_000

    # --- done line 1: the page
    out = page(checkin(ASK), T0)
    check(len(posts) == 1, "an item that waits is paged on the first pass that sees it (%d mail)" % len(posts))
    body = posts[0].get("text", "") if posts else ""
    subject = posts[0].get("subject", "") if posts else ""
    check(all(part in body for part in ("Goal: ask-goal", "Task: keep or drop the old flag", "Question: ask-goal asks: keep the old flag?", "Options:", "1. keep (recommended)", "2. drop", "Type:", "Background:")),
          "the page names the goal, task, question, options with a recommendation, the line to type and the background")
    check(body.find("Question:") < body.find("Background:") and "Reply to this mail with: 1" in body and "operate.py send ask-goal" in body,
          "the question comes before the background and the type line names the reply and the session")
    check(max(len(x) for x in body.splitlines()) <= 60, "no line of the page is longer than 60 columns")
    bg = body.split("Background:")[1].split("\nRepo:")[0].strip().splitlines()
    check(1 <= len(bg) <= 5, "the background is at most 5 lines (%d)" % len(bg))
    check(subject.startswith("Page: ask-goal needs you [q-"), "the subject names the goal and the question id")
    check(all(p.get("to") == ADDR for p in posts), "the page goes only to mail.env's address")
    long_bg = "x-goal asks: why?. " + " ".join("word%d" % i for i in range(120)) + '; options: "a" / "b"; recommended: a [none]'
    posts.clear()
    page(checkin(ASK, long_bg), T0)
    lb = posts[0]["text"].split("Background:")[1].split("\nRepo:")[0].strip().splitlines() if posts else ["x"] * 9
    check(len(lb) <= 5 and lb[-1].endswith("..."), "a long background is cut to 5 lines ending in ...")
    posts.clear()

    # --- done line 2: reminders
    page(checkin(ASK), T0 + 2 * H - 60)
    check(not posts, "no reminder before 2 hours")
    page(checkin(ASK), T0 + 2 * H)
    check(len(posts) == 1 and posts[0]["subject"].startswith("Reminder 2 of 3") and "Reminder 2 of 3" in posts[0]["text"], "a reminder goes after 2 hours, marked 2 of 3")
    page(checkin(ASK), T0 + 4 * H)
    check(len(posts) == 2 and posts[1]["subject"].startswith("Reminder 3 of 3") and "Last reminder" in posts[1]["text"], "the third mail is marked as the last reminder")
    page(checkin(ASK), T0 + 8 * H)
    check(len(posts) == 2, "at most 3 mails go for one item")
    page(checkin(ASK, ASK2), T0 + 8 * H)
    check(len(posts) == 3 and "other-goal" in posts[2]["subject"], "a second item is paged on its own, not as a reminder")
    pend = json.load(open(os.path.join(root, ".git", "loop", "mailbox.json")))
    qid = [k for k, v in pend.items() if v["slug"] == "other-goal"][0]
    sys.path.insert(0, MON)
    code = "import sys; sys.path.insert(0, %r); import page; page.answered(%r, %r)" % (MON, root, pend[qid]["key"])
    subprocess.run([sys.executable, "-c", code], cwd=root, env=env, check=True)
    page(checkin(ASK, ASK2), T0 + 11 * H)
    check(len(posts) == 3, "an answered item sends no reminder")
    page(checkin(ASK2), T0 + 12 * H)
    page(checkin(ASK, ASK2), T0 + 13 * H)
    check(len(posts) == 4 and "ask-goal" in posts[3]["subject"] and "Reminder" not in posts[3]["subject"], "an item that left and came back is a new item, paged afresh")
    posts.clear()

    # --- one path only; the old one-line mail never carries a Needs you item
    write(os.path.join(tmp, "ci.txt"), checkin(ASK2.replace("other-goal", "third-goal")))
    out = subprocess.run([sys.executable, NOTIFY, "send", "--checkin", os.path.join(tmp, "ci.txt")], cwd=root, env=env, capture_output=True, text=True)
    check(not posts, "notify.py send leaves a Needs you item to the page (no second mail)")

    # --- done line 3: only the owner's address, held when refused
    posts.clear()
    write(names, "zorblax\n")
    page(checkin('zorblax-goal asks: ok?; options: "go" / "stop"; recommended: go [none]'), T0 + 20 * H)
    sent = json.dumps(posts)
    check(len(posts) == 1 and "zorblax" not in sent and "An item waits on you" in posts[0]["text"], "a page the private scan refuses is replaced by a bare page that names no goal")
    posts.clear()
    os.remove(names)
    out = page(checkin('held-goal asks: ok?; options: "go" / "stop"; recommended: go [none]'), T0 + 21 * H)
    st = json.load(open(state))["page"]
    check(not posts and "held a page" in out and any(v.get("state") == "held" for v in st.values()), "with no private-name list nothing is sent and the item is held")
    write(names, "# no names\n")
    page(checkin('held-goal asks: ok?; options: "go" / "stop"; recommended: go [none]'), T0 + 21 * H + 1800)
    check(len(posts) == 1 and "held-goal" in posts[0]["subject"], "a held item is retried after 30 minutes and goes out once it is clean")
    posts.clear()
    page(checkin('home-goal asks: see /' + 'Users' + '/someone/secret/notes?; options: "yes" / "no"; recommended: yes [none]'), T0 + 30 * H)
    check(len(posts) == 1 and ("/" + "Users" + "/") not in json.dumps(posts) and "someone" not in json.dumps(posts), "a home path in an item is not sent")
    posts.clear()
    page(checkin('tok-goal asks: use ghp_abcdefghijklmnop12345?; options: "yes" / "no"; recommended: yes [none]'), T0 + 31 * H)
    check(len(posts) == 1 and "ghp_" not in json.dumps(posts), "a token in an item is not sent")
    posts.clear()
    page(checkin('env-goal asks: is cf-token-fixture-7Q2 ok?; options: "yes" / "no"; recommended: yes [none]'), T0 + 32 * H)
    check(len(posts) == 1 and "cf-token-fixture" not in json.dumps(posts), "a mail.env value in an item is not sent")
    posts.clear()
    page(checkin('dot-goal asks: is ~/.workflow-loop in place?; options: "yes" / "no"; recommended: yes [none]'), T0 + 33 * H)
    check(len(posts) == 1 and "~/.workflow-loop" in posts[0]["text"], "a plain mention of ~/.workflow-loop is not held")
    check(ADDR not in open(state).read() and "owner.fixture" not in open(state).read(), "no address is kept in notified.json")

    # --- switches, budget, host, concurrency
    posts.clear()
    flowset(notify_email=False)
    out = page(checkin(ASK2.replace("other-goal", "off-goal")), T0 + 40 * H)
    check(not posts and not out.strip(), "with notify_email off nothing is sent or printed")
    flowset(notify_budget=1)
    out = page(checkin(ASK2.replace("other-goal", "b1-goal"), ASK2.replace("other-goal", "b2-goal")), T0 + 41 * H)
    check(not posts and "send budget is spent" in out, "a spent send budget sends no page and says so")
    posts.clear()
    flowset()
    write(os.path.join(root, ".loop", "config.json"), json.dumps({"base": "main", "digest_mail": "smtp", "smtp_host": "evil.example.net", "smtp_port": 465}))
    out = page(checkin(ASK2.replace("other-goal", "evil-goal")), T0 + 50 * H)
    check(not posts and "smtp_host" in out, "an smtp_host outside gmail or a local host stops the mail before anything is sent")
    write(os.path.join(root, ".loop", "config.json"), json.dumps({"base": "main"}))
    posts.clear()
    cmd = [sys.executable, PAGE, "send", "--text-stdin", "--now", str(T0 + 60 * H)]
    procs = [subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=root, env=env, text=True, stdout=subprocess.PIPE) for _ in range(2)]
    for p in procs:
        p.communicate(checkin(ASK2.replace("other-goal", "race-goal")))
    check(len(posts) == 1, "two passes at once send one page (%d)" % len(posts))
    lock = state + ".lock"
    check(not os.path.exists(lock), "the lock on notified.json is released")

    # --- the tick
    agents = os.path.join(tmp, "agents")
    ie = dict(env, LOOP_AGENTS_DIR=agents, LOOP_SCHEDULE_HOME=os.path.join(tmp, "sched"))
    subprocess.run([sys.executable, MAILBOX, "install", "--root", root], env=ie, capture_output=True, text=True)
    plist = [os.path.join(agents, n) for n in os.listdir(agents)] if os.path.isdir(agents) else []
    check(plist and b"<integer>120</integer>" in open(plist[0], "rb").read(), "the mailbox tick runs every 120 seconds")
    src = open(MAILBOX).read()
    check('"page.py"' in src and "--text-stdin" in src, "the tick pages from the check-in it just drew")
    notify_src = open(NOTIFY).read()
    check(os.path.getsize(NOTIFY) <= 20480, "notify.py stays within its size cap")

    spec = open(os.path.join(top, "docs", "wiki", "spec-BOARD.md")).read()
    NEW = ("Text is plain and reads on a phone. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, "
           "naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals "
           "with progress and ETAs. I answer by reply.")
    check(NEW in spec and "One email stream carries the check-ins, and I answer by reply." not in spec, "BOARD-4 holds the approved wording")

server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
