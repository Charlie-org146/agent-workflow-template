#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-monitoring/scripts/page.py skills/workflow-monitoring/scripts/notify.py skills/workflow-monitoring/scripts/notify_gate.py skills/workflow-monitoring/scripts/mailbox.py skills/workflow-health/scripts/mail.py docs/wiki/spec-BOARD.md skills/workflow-monitoring/scripts/email_model.py skills/workflow-monitoring/scripts/mail_html.py skills/workflow-monitoring/scripts/page_send.py skills/workflow-monitoring/templates/structure.txt skills/workflow-monitoring/templates/hourly.txt skills/workflow-monitoring/templates/page.txt
"""email-page: an item that waits on the owner is paged as one mail with the goal, task, question, options with a
recommendation, the line to type and its background (at most 5 lines), within one tick; a reminder follows after 2 hours,
at most 3 mails per item, none once answered; the mail goes only to mail.env's address; a page the private scan or a leak
check refuses is replaced by a bare page or held; the shared ledger holds hashes, never item text. A local Cloudflare stub
stands in for the mail service; no real mail."""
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
MON = os.path.join(top, "skills", "workflow-monitoring", "scripts")
PAGE, NOTIFY, MAILBOX = (os.path.join(MON, n) for n in ("page.py", "notify.py", "mailbox.py"))
ADDR = "owner.fixture@example.test"
H = 3600
failed, posts, stub = [], [], {"delay": 0, "status": 200, "oks": 0}


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


class Stub(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        posts.append(json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}"))
        time.sleep(stub["delay"])
        ok = stub["status"] == 200
        stub["oks"] += ok
        body = b'{"success": true, "result": {}}' if ok else b'{"success": false, "errors": [{"code": 1, "message": "no"}]}'
        try:
            self.send_response(stub["status"])
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            pass

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()


def checkin(*items):
    return "1 running, %d waiting on you\n\nNeeds you\n%s\n\nComing up\n- next check-in in 30 minutes\n" % (
        len(items), "\n".join("%d. %s" % (i, t) for i, t in enumerate(items, 1)))


ASK = 'ask-goal asks: keep the old flag?. It is read by two scripts and a test; options: "keep" / "drop"; recommended: keep [blocks nothing]'
ASK2 = 'other-goal asks: use the new table?; options: "yes" / "no"; recommended: yes [blocks nothing]'
HK1 = "g-1: merge waiting on review; review.py record g-1"
HK2 = "g-1: its worker has sent nothing for 12m; look at its session"
POOL = "archive session pool-1 with the app (pool above pool_size)"


def ask(slug, word="ok"):
    return '%s asks: %s?; options: "go" / "stop"; recommended: go [none]' % (slug, word)


with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, "toyrepo")
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    os.makedirs(os.path.join(root, ".loop", "goals"))
    with open(os.path.join(root, ".loop", "config.json"), "w") as f:
        json.dump({"base": "main"}, f)
    with open(os.path.join(root, ".loop", "goals", "ask-goal.md"), "w") as f:
        f.write("# keep or drop the old flag\n\nThe old flag still gates one path.\n")
    os.makedirs(os.path.join(root, ".git", "loop", "runs"))
    loopdir = os.path.join(root, ".git", "loop")
    flow, env_file = os.path.join(tmp, "flow.json"), os.path.join(tmp, "mail.env")
    state, ledger = os.path.join(loopdir, "notified.json"), os.path.join(loopdir, "mail-ledger.json")
    names = os.path.join(tmp, "private-names.txt")
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=flow, DIGEST_MAIL_RETRY_SECONDS="0", LOOP_PRIVATE_NAMES=names,
               DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1])
    for name in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "DIGEST_SMTP_TEST_PORT", "LOOP_ROLE", "LOOP_MAIL_ENV"):
        env.pop(name, None)

    def write(path, text):
        with open(path, "w") as f:
            f.write(text)

    def flowset(**kw):
        write(flow, json.dumps(dict({"notify_email": True}, **kw)))

    def mailenv(to=ADDR):
        write(env_file, "DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % to)
        os.chmod(env_file, 0o600)

    printed = []

    def page(text, at, test=True, extra=None):
        cmd = [sys.executable, PAGE, "send", "--text-stdin", "--now", str(at)] + (["--test-mail-env", env_file] if test else [])
        done = subprocess.run(cmd, input=text, cwd=root, env=dict(env, **(extra or {})), capture_output=True, text=True)
        printed.append(done.stdout + done.stderr)
        return done.stdout + done.stderr

    def entries():
        try:
            return json.load(open(state)).get("page", {})
        except (OSError, ValueError):
            return {}

    def pending():
        return json.load(open(os.path.join(loopdir, "mailbox.json")))

    def py(code, extra=None):
        return subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); %s" % (MON, code)], cwd=root,
                              env=dict(env, **(extra or {})), capture_output=True, text=True)

    write(names, "# no names\n")
    mailenv()
    flowset()
    T0 = 1_800_000_000

    # --- the page (done line 1)
    out = page(checkin(ASK), T0)
    check(len(posts) == 1, "an item that waits is paged on the first pass that sees it (%d mail)" % len(posts))
    body = posts[0].get("text", "") if posts else ""
    subject = posts[0].get("subject", "") if posts else ""
    check(all(part in body for part in ("🔔 toyrepo needs a decision", "Repo      toyrepo", "Goal      ask-goal", "Task      keep or drop the old flag", "❓ ask-goal asks: keep the old flag?", "# Option", "1 keep ⭐ recommended", "2 drop", "👉 Type in the operation session:", "📝")),
          "the page names the goal, task, question, options with a recommendation, the line to type and the background")
    check(body.find("📝") < body.find("❓") < body.find("# Option") < body.find("👉") and "Reply to this mail with: 1" in body and "tell the operation session: ask-goal: keep" in " ".join(body.split()),
          "the background comes before the question, then the options, then the type line, which names the session")
    check(max(len(x) for x in body.splitlines()) <= 60, "no line of the page is longer than 60 columns")
    bg = body.split("📝")[1].split("❓")[0].strip().splitlines()
    check(1 <= len(bg) <= 5, "the background is at most 5 lines (%d)" % len(bg))
    check(subject == "🔔 [toyrepo] Needs you: ask-goal" and re.search(r"^Question id: q-\S+$", body, re.M), "the subject names the repo and the goal exactly, and the body carries the question id on its own line")
    check(all(p.get("to") == ADDR for p in posts), "the page goes only to mail.env's address")
    long_bg = "x-goal asks: why?. " + " ".join("word%d" % i for i in range(120)) + '; options: "a" / "b"; recommended: a [none]'
    posts.clear()
    page(checkin(ASK, long_bg), T0)
    lines = posts[0]["text"].split("📝")[1].split("❓")[0].strip().splitlines() if posts else ["x"] * 9
    check(len(lines) <= 5 and lines[-1].endswith("…"), "a long background is cut to 5 lines ending in …")
    posts.clear()
    page(checkin(ASK, POOL), T0)
    pb = posts[0]["text"] if posts else ""
    check(len(posts) == 1 and "Goal      operation" in pb and 0 <= pb.find("❓") < pb.find("# Option") < pb.find("- none, this one is an action for you") < pb.find("👉"), "an item with no goal slug is paged as operation, with no numbered answer")
    check("📝 none" in pb, "a housekeeping page with nothing left for Background prints none")
    posts.clear()
    page(checkin(ASK, POOL, HK1, HK2), T0)
    check(len(posts) == 2 and all("g-1" in p["subject"] for p in posts), "two housekeeping lines of one goal are two items")
    posts.clear()

    # --- reminders (done line 2)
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
    pend = pending()
    qid = [k for k, v in pend.items() if v["slug"] == "other-goal"][0]
    subprocess.run([sys.executable, MAILBOX, "reply", qid, "1 recommended"], cwd=root, env=env, capture_output=True, text=True)
    page(checkin(ASK, ASK2), T0 + 11 * H)
    check(len(posts) == 3 and entries().get(pend[qid]["key"], {}).get("state") == "answered", "an answered item sends no reminder")
    page(checkin(ASK), T0 + 12 * H)
    page(checkin(ASK, ASK2), T0 + 12 * H + 120)
    check(len(posts) == 3, "a flap inside 24 hours keeps its count")
    page(checkin(ASK2), T0 + 40 * H)
    page(checkin(ASK, ASK2), T0 + 70 * H)
    check(len(posts) == 4 and "ask-goal" in posts[3]["subject"] and "Reminder" not in posts[3]["subject"], "a recurrence after 24 hours is paged afresh")
    posts.clear()
    page("", T0 + 80 * H)
    page("1 running\n\nNeeds you\n1. truncated", T0 + 80 * H)
    check(not posts, "an empty or truncated check-in sends nothing")
    before = json.dumps(entries(), sort_keys=True)
    page("", T0 + 100 * H)
    check(json.dumps(entries(), sort_keys=True) == before, "an empty check-in does not change the state")
    page(checkin(HK2), T0 + 200 * H)
    posts.clear()
    page(checkin(HK2.replace("12m", "99m")), T0 + 200 * H + 60)
    check(not posts, "a growing number in the item text does not make a new item")
    page(checkin(ask("goal-2"), ask("goal-3")), T0 + 210 * H)
    check(len(posts) == 2, "two goals with names differing in digits are two pages")
    posts.clear()

    # --- reply routing (BR-REPLY-ROUTE) and the answered marker write (BR-ANSWER-WRITE)
    page(checkin(POOL), T0 + 300 * H)
    pend = pending()
    hqid = [k for k, v in pend.items() if v["slug"] == "operation" and not v["options"]][0]
    done = subprocess.run([sys.executable, MAILBOX, "reply", hqid, "1"], cwd=root, env=env, capture_output=True, text=True)
    check(done.returncode == 2 and "no numbered answer" in done.stdout, "a housekeeping page has no numbered answer and a number is refused")
    write(os.path.join(loopdir, "runs", "hk-goal.json"), json.dumps({"slug": "hk-goal", "goal": "g", "status": "running", "step": "build"}))
    page(checkin("hk-goal: its worker has sent nothing for 12m; look at its session"), T0 + 302 * H)
    kq = [k for k, v in pending().items() if v["slug"] == "hk-goal"][0]
    code = ("import mailbox, subprocess\nseen = []\nreal = subprocess.run\n"
            "def fake(cmd, **k):\n    if 'sessions.py' in str(cmd) or 'operate.py' in str(cmd):\n        seen.append(cmd[1].rsplit('/', 1)[-1])\n        return subprocess.CompletedProcess(cmd, 0, '', '')\n    return real(cmd, **k)\n"
            "subprocess.run = fake\nmailbox.cmd_reply(type('A', (), {'id': %r, 'text': 'done', 'root': %r})())\nprint('ROUTE', seen)" % (kq, root))
    done = py(code)
    check("ROUTE ['sessions.py']" in done.stdout, "a reply to a housekeeping page that names a real goal goes to the operation session, not the goal's worker")
    page(checkin(ask("ans-goal")), T0 + 303 * H)
    aq = [k for k, v in pending().items() if v["slug"] == "ans-goal"][0]
    code = ("import mailbox, subprocess\norig = mailbox.claim\nmailbox.claim = lambda *a, **k: 'budget' if str(a[1]).startswith('ans:') else orig(*a, **k)\n"
            "real = subprocess.run\n"
            "def fake(cmd, **k):\n    if 'sessions.py' in str(cmd) or 'operate.py' in str(cmd):\n        return subprocess.CompletedProcess(cmd, 0, '', '')\n    return real(cmd, **k)\n"
            "subprocess.run = fake\n"
            "mailbox.cmd_reply(type('A', (), {'id': %r, 'text': '1', 'root': %r})())" % (aq, root))
    done = py(code)
    queued = json.load(open(state)).get("ans_queue", [])
    check(aq not in pending() and len(queued) == 1 and "queued" in done.stdout, "when the shared answered marker cannot be written it is queued and the answer is delivered once")
    subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 304 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    check(not json.load(open(state)).get("ans_queue") and re.search(r'"ans:[0-9a-f]{16}@\d+"', open(ledger).read()) is not None, "a queued answered marker is written by the next tick")

    # --- the ledger holds hashes only (BR-ANS-HASH)
    led = open(ledger).read() if os.path.exists(ledger) else ""
    keys = list(entries().keys())  # every item key the run paged (answered ones are gone from the pending records)
    check(led != "" and "needs:" not in led and "asks" not in led and not any(hashlib.sha1(k.encode()).hexdigest()[:8] in led for k in keys),
          "the ledger holds no item text and no sha1 of an item key")
    check(re.search(r'"h[0-9a-f]{16}@\d+#1"', led) is not None, "the ledger holds an HMAC slot key")
    posts.clear()

    # --- private-name check, leaks, address (done line 3)
    write(names, "zorblax\n")
    npend = len(pending())
    out = page(checkin(ask("zorblax-goal")), T0 + 400 * H)
    check(len(pending()) == npend, "a bare page writes no pending record")
    sent = json.dumps(posts)
    check(len(posts) == 1 and "zorblax" not in sent and "An item waits on you" in posts[0]["text"], "a page the private scan refuses is replaced by a bare page that names no goal")
    check("zorblax" not in out and "Question id" not in posts[0]["text"] and posts[0]["subject"] == "🔔 An item needs you", "a refused page is named by its question id alone and the bare page carries no question id")
    posts.clear()
    os.remove(names)
    out = page(checkin(ask("held-goal")), T0 + 401 * H)
    check(not posts and "held a page" in out and any(v.get("state") == "held" for v in entries().values()), "with no private-name list nothing is sent and the item is held")
    write(names, "zorblax\n")
    posts.clear()
    tail = 'cut-goal asks: ok?. ' + "filler words here " * 80 + "zorblax tail" + '; options: "go" / "stop"; recommended: go [none]'
    out = page(checkin(tail), T0 + 401 * H + 600)
    check(len(posts) == 1 and "zorblax" not in json.dumps(posts) and "An item waits on you" in posts[0]["text"] and not posts[0].get("attachments") and not posts[0].get("attachment"), "a private name only in the cut tail of the background, which only the attachment carries in full, holds the full page and sends the bare page")
    posts.clear()
    os.remove(names)
    write(names, "# no names\n")
    page(checkin(ask("held-goal")), T0 + 401 * H + 1800)
    check(len(posts) == 1 and "held-goal" in posts[0]["subject"], "a held item is retried after 30 minutes and goes out once it is clean")
    posts.clear()
    page(checkin('home-goal asks: see /' + 'Users' + '/someone/secret/notes?; options: "yes" / "no"; recommended: yes [none]'), T0 + 410 * H)
    check(len(posts) == 1 and ("/" + "Users" + "/") not in json.dumps(posts) and "someone" not in json.dumps(posts), "a home path in an item is not sent")
    posts.clear()
    page(checkin('tok-goal asks: use ghp_abcdefghijklmnop12345?; options: "yes" / "no"; recommended: yes [none]'), T0 + 411 * H)
    check(len(posts) == 1 and "ghp_" not in json.dumps(posts), "a token in an item is not sent")
    posts.clear()
    page(checkin('env-goal asks: is cf-token-fixture-7Q2 ok?; options: "yes" / "no"; recommended: yes [none]'), T0 + 412 * H)
    check(len(posts) == 1 and "cf-token-fixture" not in json.dumps(posts), "a mail.env value in an item is not sent")
    posts.clear()
    page(checkin('hex-goal asks: is %s ok?; options: "yes" / "no"; recommended: yes [none]' % ("ab12" * 16)), T0 + 413 * H)
    n1 = len(posts)
    gitenv = dict(env, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e.t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e.t")
    subprocess.run(["git", "commit", "--allow-empty", "-q", "-m", "x"], cwd=root, capture_output=True, env=gitenv)
    sha_ = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip()
    page(checkin('sha-goal asks: is %s merged?; options: "yes" / "no"; recommended: yes [none]' % sha_), T0 + 414 * H)
    check(n1 == 1 and "ab12ab12" not in posts[0]["text"] and len(posts) == 2 and sha_ in posts[1]["text"], "a 64-hex string is refused and a commit id of this repo passes")
    posts.clear()
    page(checkin('dot-goal asks: is ~/.workflow-loop in place?; options: "yes" / "no"; recommended: yes [none]'), T0 + 415 * H)
    check(len(posts) == 1 and "~/.workflow-loop" in posts[0]["text"], "a plain mention of ~/.workflow-loop is not held")
    check(ADDR not in open(state).read() and "owner.fixture" not in open(state).read(), "no address is kept in notified.json")
    check(all(ADDR not in x and "cf-token-fixture" not in x and "asks" not in x for x in printed), "the printed lines carry no item text, address or secret")
    posts.clear()
    mailenv("a@example.test,b@example.test")
    out = page(checkin(ask("comma-goal")), T0 + 420 * H)
    check(not posts and "not usable" in out, "a comma list in DIGEST_TO sends nothing")
    mailenv()
    posts.clear()
    hostile = os.path.join(tmp, "hostile.env")
    write(hostile, "DIGEST_TO=evil@example.test\nDIGEST_FROM=x@example.test\nCLOUDFLARE_ACCOUNT_ID=a\nCLOUDFLARE_EMAIL_TOKEN=b\n")
    os.chmod(hostile, 0o600)
    page(checkin(ask("env-goal2")), T0 + 421 * H, extra={"DIGEST_TO": "evil@example.test"})
    check(len(posts) == 1 and all(p["to"] == ADDR for p in posts), "a hostile DIGEST_TO in the environment is ignored")
    posts.clear()
    page(checkin(ask("env-goal3")), T0 + 422 * H, test=False, extra={"LOOP_MAIL_ENV": hostile, "DIGEST_TO": "evil@example.test"})
    check(not posts, "LOOP_MAIL_ENV and DIGEST_MAIL_API without the test argument are ignored")
    posts.clear()
    page(checkin('loc-goal asks: should owner.fixture see this?; options: "yes" / "no"; recommended: yes [none]'), T0 + 412 * H + 60)
    check(len(posts) == 1 and "owner.fixture" not in posts[0]["text"] + posts[0]["subject"] + posts[0].get("html", "") and posts[0]["subject"] == "🔔 An item needs you", "the owner's address local part in an item is not sent")
    stage = os.path.join(loopdir, "page-tmp")
    check(os.path.isdir(stage) and oct(os.stat(stage).st_mode & 0o777) == "0o700" and not os.listdir(stage), "the page folder is private and the page file is deleted")
    old = os.path.join(stage, "old.json")
    write(old, "x")
    os.utime(old, (1_000_000_000, 1_000_000_000))
    page(checkin(ask("sweep-goal")), T0 + 423 * H)
    check(not os.path.exists(old), "a file left in the page folder is swept")
    os.chmod(stage, 0o755)
    posts.clear()
    out = page(checkin(ask("mode-goal")), T0 + 424 * H)
    os.chmod(stage, 0o700)
    check(not posts and "not a private directory" in out, "a page folder with the wrong mode holds the page")
    fpath = os.path.join(tmp, "page.json")
    with open(fpath, "wb") as f:
        f.write(json.dumps({"subject": "s", "text": "t", "html": "h"}).encode())
    done = subprocess.run([sys.executable, PAGE, "one", "--root", root, "--file", fpath, "--sha", "0" * 64, "--to-sha", hashlib.sha256(ADDR.encode()).hexdigest(),
                           "--lkey", "hx@1#1", "--ans", "ans:x@1", "--test-mail-env", env_file], cwd=root, env=env, capture_output=True, text=True)
    check("RESULT stop" in done.stdout and not posts, "a page file that does not match its hash is not sent")

    # --- switches, limits, machines, failures
    posts.clear()
    flowset(notify_email=False)
    out = page(checkin(ask("off-goal")), T0 + 430 * H)
    check(not posts and not out.strip(), "with notify_email off nothing is sent or printed")
    flowset()
    cmd = [sys.executable, PAGE, "send", "--text-stdin", "--now", str(T0 + 440 * H), "--test-mail-env", env_file]
    procs = [subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=root, env=env, text=True, stdout=subprocess.PIPE) for _ in range(2)]
    for p in procs:
        p.communicate(checkin(ask("race-goal")))
    check(len(posts) == 1, "two passes at once send one page (%d)" % len(posts))
    check(not os.path.exists(state + ".lock"), "the lock on notified.json is released")
    posts.clear()
    real = time.time()
    obj = json.load(open(state))
    obj["page_log"] = []  # the fixture's earlier first pages carry made-up times; this case runs on the real clock
    write(state, json.dumps(obj))
    page(checkin(ask("lost-goal")), real)
    saved = open(state).read()
    posts.clear()
    os.remove(state)
    page(checkin(ask("lost-goal")), real + 60)
    check(not posts, "a lost notified.json does not re-page the same day, and a second machine sends nothing for a paged slot")
    write(state, saved)
    page(checkin(*[ask("flood-%d" % i) for i in range(1, 8)]), T0 + 450 * H, extra={"LOOP_PAGE_START": "100"})
    check(len(posts) <= 6 and "more than 6 first pages" in printed[-1], "the flood guard holds new items past 6 in an hour")
    posts.clear()
    stub["status"] = 400
    page(checkin(ask("ref-goal")), T0 + 460 * H)
    e = [v for k, v in entries().items() if "ref-goal" in k][0]
    check(e["count"] == 0 and e.get("tries") == 1, "a refused send gives the slot back")
    stub["status"] = 200
    ok0 = stub["oks"]
    page(checkin(ask("ref-goal")), T0 + 460 * H + 120)
    check(stub["oks"] == ok0 + 1, "a clean retry after a refusal sends one mail")
    stub["delay"] = 4
    page(checkin(ask("slow-goal"), ask("slow-goal2")), T0 + 470 * H, extra={"LOOP_PAGE_ITEM_KILL": "1", "LOOP_PAGE_START": "1"})
    slow = [v for k, v in entries().items() if "slow-goal" in k]
    check(any(v.get("count") == 1 for v in slow), "a send killed at its limit keeps the slot")
    check(len(slow) == 1, "the start limit defers the next item after a slow one")
    stub["delay"] = 0
    time.sleep(5)
    n2 = len(posts)
    page(checkin(ask("slow-goal"), ask("slow-goal2")), T0 + 470 * H + 60)
    check(not any(p["subject"].startswith("Reminder") for p in posts[n2:]), "a killed send is not repeated before its reminder time")

    # --- named build rules: flood priority, release result, claim value, rest liveness
    posts.clear()
    hks = ["hk-%d: its worker has sent nothing for 5m; look at its session" % i for i in range(1, 7)]
    page(checkin(*hks, ask("prio-goal")), T0 + 500 * H, extra={"LOOP_PAGE_START": "100"})
    check(len(posts) == 5 and any("prio-goal" in p["subject"] for p in posts), "a question is served before housekeeping lines when the flood guard holds some")
    data = json.dumps({"subject": "s", "text": "t", "html": "h"}).encode()
    fpath = os.path.join(tmp, "rel.json")
    with open(fpath, "wb") as f:
        f.write(data)
    stub["status"] = 400
    code = ("import mailbox, page\norig = mailbox.claim\n"
            "def claim(*a, **k):\n    if k.get('release'):\n        raise OSError('write failed')\n    return orig(*a, **k)\n"
            "mailbox.claim = claim\n"
            "page.one(type('A', (), {'root': %r, 'file': %r, 'sha': %r, 'to_sha': %r, 'lkey': 'hrel@1#1', 'ans': 'ans:rel@1', 'test_mail_env': %r})())" % (
                root, fpath, hashlib.sha256(data).hexdigest(), hashlib.sha256(ADDR.encode()).hexdigest(), env_file))
    done = py(code)
    stub["status"] = 200
    check("RESULT stuck" in done.stdout, "a claim that cannot be released after a refusal is reported stuck and the item stays due")
    ok0 = stub["oks"]
    one_cmd = [sys.executable, PAGE, "one", "--root", root, "--file", fpath, "--sha", hashlib.sha256(data).hexdigest(), "--to-sha", hashlib.sha256(ADDR.encode()).hexdigest(),
               "--lkey", "hrel@1#1", "--ans", "ans:rel@1", "--test-mail-env", env_file]
    young = subprocess.run(one_cmd, cwd=root, env=env, capture_output=True, text=True)
    check("RESULT budget" in young.stdout and stub["oks"] == ok0, "a claim younger than a minute is not reclaimed while another sender may be mid-send, and its slot goes back")
    led = json.load(open(ledger))
    led["sent"]["hrel@1#1"] = led["sent"]["hrel@1#1"].rpartition("@")[0] + "@1"
    write(ledger, json.dumps(led))
    again = subprocess.run(one_cmd, cwd=root, env=env, capture_output=True, text=True)
    check("RESULT ok" in again.stdout and stub["oks"] == ok0 + 1, "an unsent claim of this machine is reclaimed and the page still goes out")
    bad = json.dumps({"subject": "s", "text": "t", "html": "h", "attachment": {"name": "evil.exe", "type": "text/html", "text": "x"}}).encode()
    bpath = os.path.join(tmp, "badatt.json")
    with open(bpath, "wb") as f:
        f.write(bad)
    ok1, posts1 = stub["oks"], len(posts)
    badrun = subprocess.run([sys.executable, PAGE, "one", "--root", root, "--file", bpath, "--sha", hashlib.sha256(bad).hexdigest(), "--to-sha", hashlib.sha256(ADDR.encode()).hexdigest(),
                             "--lkey", "hatt@1#1", "--ans", "ans:att@1", "--test-mail-env", env_file], cwd=root, env=env, capture_output=True, text=True)
    check("RESULT stop" in badrun.stdout and stub["oks"] == ok1 and len(posts) == posts1, "a staged page with an invalid attachment answers stop and sends nothing")
    code = ("import mailbox, tempfile, json, os\nd = tempfile.mkdtemp()\nmailbox.claim(d, 'a', '/nonexistent', None, free=True)\nmailbox.claim(d, 'b', '/nonexistent', None)\n"
            "led = json.load(open(os.path.join(d, 'mail-ledger.json')))\nprint('VAL', led['sent']['a'], led['sent']['b'], len(led['times']))")
    done = py(code)
    vals = re.search(r"VAL (\S+) (\S+) (\d+)", done.stdout)
    check(vals is not None and re.fullmatch(r"\w+@\d+", vals.group(1)) and "@" not in vals.group(2) and vals.group(3) == "1", "a free claim keeps its time in the value and not in the budget list, a plain claim keeps neither")
    pidf = os.path.join(loopdir, "tick-rest.pid")
    sleeper = subprocess.Popen(["sleep", "20"])
    write(pidf, str(sleeper.pid))
    subprocess.run([sys.executable, PAGE, "tick", "--root", root], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    check(open(pidf).read() == str(sleeper.pid), "a second tick does not start the old tick work while the first is alive")
    sleeper.kill()
    sleeper.wait()
    os.path.exists(pidf + ".at") and os.remove(pidf + ".at")
    subprocess.run([sys.executable, PAGE, "tick", "--root", root], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    for _ in range(100):
        if not os.path.exists(pidf):
            break
        time.sleep(0.2)
    check(not os.path.exists(pidf), "the old tick work starts again once the earlier one is gone and removes its pid file when it ends")

    # --- the fast source (BR-TWO-SOURCES)
    write(os.path.join(loopdir, "runs", "fast-goal.json"), json.dumps({"slug": "fast-goal", "goal": "g", "status": "waiting", "step": "build", "waiting": {"ask": "use the fast path?", "words": ["yes", "no"], "recommend": "yes"}}))
    write(os.path.join(loopdir, "runs", "rv-goal.json"), json.dumps({"slug": "rv-goal", "goal": "g", "status": "running", "step": "pr", "review_wait": True}))
    posts.clear()
    subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 600 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    subs = [p["subject"] for p in posts]
    check(any("fast-goal" in s for s in subs) and any("rv-goal" in s for s in subs), "the fast source pages a question and a merge waiting on review from the run records alone")
    n = len(posts)
    page(checkin('fast-goal asks: use the fast path?; options: "yes" / "no"; recommended: yes [holds up nothing]'), T0 + 600 * H + 30)
    check(len(posts) == n, "a question seen by both sources is paged once")
    write(os.path.join(loopdir, "runs", "fast-goal.json"), json.dumps({"slug": "zorblax-fast", "goal": "g", "status": "waiting", "step": "build", "waiting": {"ask": "flagged?", "words": ["yes", "no"], "recommend": "yes"}}))
    os.rename(os.path.join(loopdir, "runs", "fast-goal.json"), os.path.join(loopdir, "runs", "zorblax-fast.json"))
    write(names, "zorblax\n")
    posts.clear()
    subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 610 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    check(any(p["subject"] == "🔔 An item needs you" for p in posts) and "zorblax" not in json.dumps(posts), "a fast-source item carrying a flagged name goes out as a bare page that names nothing")
    os.remove(names)
    posts.clear()
    os.remove(os.path.join(loopdir, "runs", "zorblax-fast.json"))
    write(os.path.join(loopdir, "runs", "held-fast.json"), json.dumps({"slug": "held-fast", "goal": "g", "status": "waiting", "step": "build", "waiting": {"ask": "held?", "words": ["a", "b"], "recommend": "a"}}))
    out = subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 620 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    check(not any("held-fast" in p["subject"] for p in posts) and "held a page" in out.stdout + out.stderr, "with no private-name list a fast-source item is held and nothing is sent")
    write(names, "# no names\n")

    # --- the tick is cut at its cap, the page pass never stops the tick, odd state files, a hung old tick work
    write(os.path.join(loopdir, "runs", "cap-goal.json"), json.dumps({"slug": "cap-goal", "goal": "g", "status": "waiting", "step": "build", "waiting": {"ask": "cap?", "words": ["a", "b"], "recommend": "a"}}))
    stub["delay"] = 6
    began = time.time()
    out = subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 700 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=dict(env, LOOP_TICK_CAP="2"), capture_output=True, text=True, timeout=120)
    check(time.time() - began < 25 and "the page pass stopped" in out.stdout + out.stderr, "the tick is cut at its cap and says so")
    stub["delay"] = 0
    time.sleep(7)
    os.remove(os.path.join(loopdir, "runs", "cap-goal.json"))
    saved = open(state).read()
    obj = json.loads(saved)
    obj["page"] = ["not", "a", "map"]
    write(state, json.dumps(obj))
    out = page(checkin(ask("odd-goal")), T0 + 710 * H)
    check(len(posts) >= 1 and "Traceback" not in out, "a page value that is not a map does not stop the page pass")
    posts.clear()
    mpath = os.path.join(loopdir, "mailbox.json")
    write(mpath, "{not json")
    page(checkin(ask("bad-goal")), T0 + 711 * H)
    check(os.path.exists(mpath + ".bad") and any(v.get("slug") == "bad-goal" for v in pending().values()), "an unreadable pending file is kept aside and not wiped")
    pidf = os.path.join(loopdir, "tick-rest.pid")
    hung = subprocess.Popen(["sleep", "30"])
    write(pidf, str(hung.pid))
    os.utime(pidf, (1_000_000_000, 1_000_000_000))
    if os.path.exists(pidf + ".at"):
        os.remove(pidf + ".at")
    subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--test-mail-env", env_file], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    check(not os.path.exists(pidf) or open(pidf).read() != str(hung.pid), "a pid file older than 10 minutes is a hung or recycled one and does not block the old tick work")
    hung.kill()
    hung.wait()
    for _ in range(100):
        if not os.path.exists(pidf):
            break
        time.sleep(0.2)

    # --- fixes from the second review: odd shapes, a cut that cannot be swallowed, answered with a failed release, a pending-file race
    obj = json.load(open(state))
    obj["page_log"] = [1.0, 2.0]
    write(state, json.dumps(obj))
    posts.clear()
    out = page(checkin(ask("oldlog-goal")), T0 + 720 * H)
    check(len(posts) == 1 and "Traceback" not in out, "a page log from an older shape (plain numbers) is read without a crash")
    write(state, json.dumps({"ans_queue": [["abc", 1]], "page_log": [[T0, 1]], "page": {}, "sent": {}}))
    py("import notify_gate as g; g.save(%r, {'sent': {'x': 'y'}})" % state)
    kept = json.load(open(state))
    check(kept.get("ans_queue") == [["abc", 1]] and kept.get("page_log") == [[T0, 1]], "a slow notify.py save keeps the answer queue and the page log that page.py wrote")
    done = py("import page; print('CUT', issubclass(page.Cut, BaseException) and not issubclass(page.Cut, Exception))")
    check("CUT True" in done.stdout, "the tick cap is not an Exception, so no handler inside a step can swallow it")
    done = py("import page_text as t, types\nt.signal = types.SimpleNamespace()\nt.cut(5, 'x')\nt.uncut()\nprint('NOALARM ok')")
    check("NOALARM ok" in done.stdout, "cut and uncut do nothing and do not crash where SIGALRM is absent (Windows)")
    done = py("import page_text as t, signal\nt.cut(5, 'x')\nprint('ARMED', signal.alarm(0) > 0)")
    check("ARMED True" in done.stdout, "cut arms the alarm where SIGALRM exists (POSIX behaviour kept)")
    here = os.path.dirname(PAGE)
    page_src = open(PAGE).read()
    texts = {n: open(os.path.join(here, n)).read() for n in ("page.py", "page_text.py", "page_fast.py")}
    check(not any(re.search(r"os\.kill\(.*,\s*0\)", line) for t in texts.values() for line in t.split("\n")) and "proctree.probe(" in page_src and "signal." not in page_src,
          "no raw os.kill(pid, 0) is left in page.py, page_text.py or page_fast.py, and page.py makes no direct signal call")
    check("SOURCE + START + KILL + 3 * LOCK" in open(PAGE).read(), "the default tick cap is the sum of the limits")
    ansled = json.load(open(ledger)) if os.path.exists(ledger) else {"sent": {}, "times": []}
    ansled.setdefault("sent", {})["ans:zz@1"] = "mac@1"
    write(ledger, json.dumps(ansled))
    code = ("import mailbox, page\norig = mailbox.claim\n"
            "def claim(*a, **k):\n    if k.get('release'):\n        raise OSError('write failed')\n    return orig(*a, **k)\n"
            "mailbox.claim = claim\n"
            "page.one(type('A', (), {'root': %r, 'file': %r, 'sha': %r, 'to_sha': %r, 'lkey': 'hans@1#1', 'ans': 'ans:zz@1', 'test_mail_env': %r})())" % (
                root, fpath, hashlib.sha256(data).hexdigest(), hashlib.sha256(ADDR.encode()).hexdigest(), env_file))
    done = py(code)
    check("RESULT answered" in done.stdout, "an answered item ends even when its claim cannot be released")
    page(checkin(ask("race-q")), T0 + 730 * H)
    rq = [k for k, v in pending().items() if v["slug"] == "race-q"][0]
    code = ("import json, mailbox, page, subprocess\nreal = subprocess.run\n"
            "def fake(cmd, **k):\n    if 'sessions.py' in str(cmd) or 'operate.py' in str(cmd):\n        return subprocess.CompletedProcess(cmd, 0, '', '')\n    return real(cmd, **k)\n"
            "subprocess.run = fake\nold = page.answered\n"
            "def answered(root, asked):\n    m = mailbox.read_json(%r)\n    m['q-added'] = {'slug': 'x', 'options': [], 'recommended': 0, 'risky': False, 'action': 'x'}\n    mailbox.write_json(%r, m)\n    return old(root, asked)\n"
            "page.answered = answered\nmailbox.cmd_reply(type('A', (), {'id': %r, 'text': '1', 'root': %r})())" % (os.path.join(loopdir, "mailbox.json"), os.path.join(loopdir, "mailbox.json"), rq, root))
    py(code)
    check("q-added" in pending() and rq not in pending(), "a question record added while a reply is being recorded is not lost")

    # --- a persistent stop backs off (BR-RELEASE-RESULT pacing)
    cfgp = os.path.join(root, ".loop", "config.json")
    write(cfgp, json.dumps({"base": "main", "digest_mail": "smtp", "smtp_host": "evil.example.net", "smtp_port": 465}))
    outs = [page(checkin(ask("stop-goal")), T0 + 740 * H + 40 * i) for i in range(4)]
    check(all("not sent (stop)" in x for x in outs[:3]) and "not sent" not in outs[3], "a persistent stop counts as a try and backs off after three")
    write(cfgp, json.dumps({"base": "main"}))

    # --- from the final review: the fast source keeps the check-in's filters, a marker neither written nor queued keeps the question, the page log is pruned
    write(os.path.join(loopdir, "runs", "stopped-rv.json"), json.dumps({"slug": "stopped-rv", "goal": "g", "status": "stopped", "step": "pr", "review_wait": True}))
    write(os.path.join(loopdir, "runs", "leave-rv.json"), json.dumps({"slug": "leave-rv", "goal": "g", "status": "running", "step": "pr", "release": "leave", "review_wait": True}))
    done = py("import page_fast; print('LINES', page_fast.lines(%r))" % root)
    check("stopped-rv" not in done.stdout and "leave-rv" not in done.stdout and "rv-goal" in done.stdout, "the fast source hides a stopped goal and a goal with no release, as the check-in does")
    os.remove(os.path.join(loopdir, "runs", "stopped-rv.json"))
    os.remove(os.path.join(loopdir, "runs", "leave-rv.json"))
    page(checkin(ask("nq-goal")), T0 + 750 * H)
    nq = [k for k, v in pending().items() if v["slug"] == "nq-goal"][0]
    code = ("import mailbox, page, subprocess\norig = mailbox.claim\nmailbox.claim = lambda *a, **k: 'budget' if str(a[1]).startswith('ans:') else orig(*a, **k)\n"
            "page.update = lambda *a, **k: False\nreal = subprocess.run\n"
            "def fake(cmd, **k):\n    if 'sessions.py' in str(cmd) or 'operate.py' in str(cmd):\n        return subprocess.CompletedProcess(cmd, 0, '', '')\n    return real(cmd, **k)\n"
            "subprocess.run = fake\nmailbox.cmd_reply(type('A', (), {'id': %r, 'text': '1', 'root': %r})())" % (nq, root))
    py(code)
    check(nq in pending(), "when the answered marker can be neither written nor queued the question stays pending")
    obj = json.load(open(state))
    obj["page_log"] = [[1.0, 1], [T0 + 750 * H - 7200, 1]]
    write(state, json.dumps(obj))
    page(checkin(ask("prune-goal")), T0 + 751 * H)
    log = json.load(open(state)).get("page_log", [])
    check(log and all(T0 + 751 * H - x[0] < 3600 for x in log), "the page log keeps only the last hour")

    # --- from the last review: an odd item never stops the others, a held item counts against the flood guard, the pending file is locked
    write(os.path.join(loopdir, "runs", "sur-goal.json"), json.dumps({"slug": "sur-goal", "goal": "g", "status": "waiting", "step": "build", "waiting": {"ask": "odd \ud800 text?", "words": ["a", "b"], "recommend": "a"}}))
    write(os.path.join(loopdir, "runs", "zz-after-goal.json"), json.dumps({"slug": "zz-after-goal", "goal": "g", "status": "waiting", "step": "build", "waiting": {"ask": "later question?", "words": ["a", "b"], "recommend": "a"}}))
    posts.clear()
    subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 760 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    check(any("zz-after-goal" in p["subject"] for p in posts), "a lone surrogate in one item does not stop the pages behind it")
    os.remove(os.path.join(loopdir, "runs", "sur-goal.json"))
    os.remove(os.path.join(loopdir, "runs", "zz-after-goal.json"))
    obj = json.load(open(state))
    obj["page_log"] = []
    write(state, json.dumps(obj))
    os.remove(names)
    page(checkin(*[ask("hold-%d" % i) for i in range(1, 9)]), T0 + 770 * H, extra={"LOOP_PAGE_START": "100"})
    write(names, "# no names\n")
    posts.clear()
    page(checkin(*[ask("hold-%d" % i) for i in range(1, 9)]), T0 + 770 * H + 1800, extra={"LOOP_PAGE_START": "100"})
    check(len(posts) == 6, "held items count against the flood guard, so at most 6 first pages go out an hour (%d)" % len(posts))
    posts.clear()
    lockdir = os.path.join(loopdir, "mailbox.json.lock")
    os.mkdir(lockdir)
    out = page(checkin(ask("lock-goal")), T0 + 780 * H, extra={"LOOP_LOCK_WAIT": "0.5"})
    os.path.isdir(lockdir) and os.rmdir(lockdir)
    check(not any("lock-goal" in p["subject"] for p in posts), "a locked pending file holds the page for the next tick")
    page(checkin(ask("lock-goal")), T0 + 780 * H + 60)
    check(any("lock-goal" in p["subject"] for p in posts), "the page goes out once the pending file is free")

    # --- from the merged-head pair: a done goal waiting on review, one key from both sources, odd shapes, a locked pending file at reply
    write(os.path.join(loopdir, "runs", "dn-goal.json"), json.dumps({"slug": "dn-goal", "goal": "g", "status": "done", "step": "release", "pr": "https://example.test/pull/1", "review_wait": True}))
    done = py("import page_fast; print('LINES', page_fast.lines(%r))" % root)
    check("dn-goal: merge waiting on review" in done.stdout, "the fast source pages a done goal that waits on a review")
    code = ("import board_lines, page_fast\ncalls = []\nboard_lines.state = lambda url, root: (calls.append(url), 'MERGED')[1]\n"
            "print('LINES', page_fast.lines(%r))\nprint('LINES2', page_fast.lines(%r))\nprint('CALLS', len(calls))" % (root, root))
    done = py(code)
    lns = [x for x in done.stdout.splitlines() if x.startswith("LINES")]
    check(len(lns) == 2 and all("dn-goal" not in x for x in lns) and "CALLS 1" in done.stdout, "a done goal whose pull request is merged on GitHub is not paged, and the merged answer is kept")
    os.path.exists(os.path.join(loopdir, "page-merged.json")) and os.remove(os.path.join(loopdir, "page-merged.json"))
    os.remove(os.path.join(loopdir, "runs", "dn-goal.json"))
    write(os.path.join(loopdir, "runs", "br-goal.json"), json.dumps({"slug": "br-goal", "goal": "g", "status": "waiting", "step": "build", "waiting": {"ask": "bracket?", "words": ["a", "ship [now]"], "recommend": "ship [now]"}}))
    posts.clear()
    subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 790 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    n = len([p for p in posts if "br-goal" in p["subject"]])
    page(checkin('br-goal asks: bracket?; options: "a" / "ship [now]"; recommended: ship [now] [blocks nothing]'), T0 + 790 * H + 30)
    check(n == 1 and len([p for p in posts if "br-goal" in p["subject"]]) == 1, "a question with a bracket of its own gets one key from both sources")
    os.remove(os.path.join(loopdir, "runs", "br-goal.json"))
    obj = json.load(open(state))
    obj["page"]["needs:junk:x"] = "not a dict"
    obj["ans_queue"] = ["bad", 7, ["h", 1, 2]]
    write(state, json.dumps(obj))
    posts.clear()
    out = page(checkin(ask("shape-goal")), T0 + 800 * H)
    check(len(posts) == 1 and "Traceback" not in out, "odd shapes in the state file (an entry that is not a map, a malformed answer queue) do not stop the pass")
    subprocess.run([sys.executable, PAGE, "tick", "--root", root, "--now", str(T0 + 801 * H), "--test-mail-env", env_file, "--no-rest"], cwd=root, env=env, capture_output=True, text=True, timeout=120)
    page(checkin(ask("shape-q")), T0 + 802 * H)
    sq = [k for k, v in pending().items() if v["slug"] == "shape-q"][0]
    lockdir = os.path.join(loopdir, "mailbox.json.lock")
    os.mkdir(lockdir)
    code = ("import mailbox, subprocess\nreal = subprocess.run\n"
            "def fake(cmd, **k):\n    if 'sessions.py' in str(cmd) or 'operate.py' in str(cmd):\n        return subprocess.CompletedProcess(cmd, 0, '', '')\n    return real(cmd, **k)\n"
            "subprocess.run = fake\nmailbox.cmd_reply(type('A', (), {'id': %r, 'text': '1', 'root': %r})())" % (sq, root))
    done = py(code)
    os.path.isdir(lockdir) and os.rmdir(lockdir)
    check("stays listed" in done.stdout and sq in pending(), "a reply with the pending file locked says the question stays listed")

    # --- from the final adversarial reader: the question-first order and the sent mark each need their own toy
    obj = json.load(open(state))
    obj["page_log"] = []
    write(state, json.dumps(obj))
    posts.clear()
    hkp = ["hkp-%d: its worker has sent nothing for 5m; look at its session" % i for i in range(1, 5)]
    page(checkin(*hkp, *[ask("qp-%d" % i) for i in range(1, 9)]), T0 + 810 * H, extra={"LOOP_PAGE_START": "100"})
    check(len(posts) == 6 and all("qp-" in p["subject"] for p in posts), "with more questions than slots questions take every first page and no housekeeping line goes out")
    posts.clear()
    real = time.time()
    obj = json.load(open(state))
    obj["page_log"] = []
    write(state, json.dumps(obj))
    page(checkin(ask("mark-goal")), real)
    saved = open(state).read()
    led = json.load(open(ledger))
    led["sent"] = {k: (v.rpartition("@")[0] + "@1!" if v.endswith("!") else v) for k, v in led["sent"].items()}
    write(ledger, json.dumps(led))
    posts.clear()
    os.remove(state)
    page(checkin(ask("mark-goal")), real + 120)
    check(len(posts) == 0 and any(v.endswith("@1!") for v in json.load(open(ledger))["sent"].values()), "a sent page marks its claim so a lost state file a minute later cannot resend it")
    write(state, saved)

    # --- the slow pass renders the real full check-in every few minutes and pages a line only it carries (the old "the tick prints the check-in" property)
    root2 = os.path.join(tmp, "toyrepo2")
    subprocess.run(["git", "init", "-q", "-b", "main", root2], check=True)
    os.makedirs(os.path.join(root2, ".loop"))
    write(os.path.join(root2, ".loop", "config.json"), json.dumps({"base": "main"}))
    os.makedirs(os.path.join(root2, ".git", "loop", "runs"))
    posts.clear()
    subprocess.run([sys.executable, PAGE, "rest", "--root", root2, "--test-mail-env", env_file], cwd=root2, env=env, capture_output=True, text=True, timeout=300)
    flat = [" ".join(p["text"].split()) for p in posts if "Needs you: operation" in p["subject"]]
    check(any("check-in timer is missing" in x for x in flat), "the slow pass renders the full check-in and pages a line only the full check-in carries")
    posts.clear()

    # --- the tick limits (BR-TICK-300)
    src = open(PAGE).read()
    consts = dict(zip(("SOURCE", "START", "KILL", "LOCK"), map(int, re.search(r"SOURCE, START, KILL, LOCK, FULL = (\d+), (\d+), (\d+), (\d+), (\d+)", src).groups()[:4])))
    tick = consts["SOURCE"] + consts["START"] + consts["KILL"] + 3 * consts["LOCK"]
    interval = int(re.search(r'"StartInterval": (\d+)', open(MAILBOX).read()).group(1))
    check(tick <= interval, "the tick ends inside its interval (%d s of %d)" % (tick, interval))
    skipped = 2 * interval + consts["SOURCE"] + consts["KILL"] + 3 * consts["LOCK"]
    check(skipped <= 300, "the first page is out within 300 s even if one fire is skipped (%d s)" % skipped)
    agents = os.path.join(tmp, "agents")
    ie = dict(env, LOOP_AGENTS_DIR=agents, LOOP_SCHEDULE_HOME=os.path.join(tmp, "sched"))
    subprocess.run([sys.executable, MAILBOX, "install", "--root", root], env=ie, capture_output=True, text=True)
    plist = [os.path.join(agents, n) for n in os.listdir(agents)] if os.path.isdir(agents) else []
    check(bool(plist) and b"<integer>%d</integer>" % interval in open(plist[0], "rb").read(), "the mailbox tick runs every 40 seconds")
    check(os.path.getsize(NOTIFY) <= 20480 and os.path.getsize(MAILBOX) <= 20480 and os.path.getsize(PAGE) <= 20480, "the scripts stay within their size cap")

    spec = open(os.path.join(top, "docs", "wiki", "spec-BOARD.md")).read()
    NEW = 'Each check-in email has a plain-text body that reads on a phone and an attached HTML version with tables; both carry the same sections, marked with the same emoji headings. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals with progress and ETAs. I answer by reply.'
    check(NEW in spec and "One email stream carries the check-ins, and I answer by reply." not in spec and "Text is plain and reads on a phone. One email stream carries the check-ins: a page within 5 minutes" not in spec, "BOARD-4 holds the approved wording")

server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
