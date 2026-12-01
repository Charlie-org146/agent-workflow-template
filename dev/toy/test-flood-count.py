#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-monitoring/scripts/page.py skills/workflow-monitoring/scripts/page_text.py skills/workflow-monitoring/scripts/notify.py skills/workflow-monitoring/scripts/mailbox.py
"""flood-count-fix: the per-hour cap of first pages counts only DELIVERED pages (a refused or otherwise undelivered attempt
leaves no row and does not hold later items, the cap stays 6), and once the cap frees the page held longest goes first
(a newer item listed before it does not jump ahead). A local stub stands in for the mail service (it refuses a goal named
bad-goal and nothing else when asked); a temp repo, a temp flow file and a temp mail.env; no real mail, no real secret."""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
PAGE = os.path.join(top, "skills", "workflow-monitoring", "scripts", "page.py")
ADDR, H, T0 = "owner.fixture@example.test", 3600, 1_800_000_000
failed, posts, stub = [], [], {"refuse": ()}


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


class Stub(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        posts.append(body)
        ok = not any(word in body.get("subject", "") for word in stub["refuse"])
        out = b'{"success": true, "result": {}}' if ok else b'{"success": false, "errors": [{"code": 1, "message": "no"}]}'
        self.send_response(200 if ok else 400)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=server.serve_forever, daemon=True).start()


def ask(slug):
    return '%s asks: ok?; options: "go" / "stop"; recommended: go [none]' % slug


def checkin(*slugs):
    return "1 running, %d waiting on you\n\nNeeds you\n%s\n\nComing up\n- next check-in in 30 minutes\n" % (
        len(slugs), "\n".join("%d. %s" % (i, ask(s)) for i, s in enumerate(slugs, 1)))


with tempfile.TemporaryDirectory() as tmp:
    flow, env_file, names = os.path.join(tmp, "flow.json"), os.path.join(tmp, "mail.env"), os.path.join(tmp, "private-names.txt")
    env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_FLOW=flow, DIGEST_MAIL_RETRY_SECONDS="0", LOOP_PRIVATE_NAMES=names,
               DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1])
    for name in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "DIGEST_SMTP_TEST_PORT", "LOOP_ROLE", "LOOP_MAIL_ENV"):
        env.pop(name, None)
    for path, text in ((names, "# no names\n"), (flow, json.dumps({"notify_email": True})),
                       (env_file, "DIGEST_TO=%s\nDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % ADDR)):
        with open(path, "w") as f:
            f.write(text)
    os.chmod(env_file, 0o600)

    def fresh(name):
        root = os.path.join(tmp, name)
        subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
        os.makedirs(os.path.join(root, ".loop", "goals"))
        os.makedirs(os.path.join(root, ".git", "loop", "runs"))
        with open(os.path.join(root, ".loop", "config.json"), "w") as f:
            json.dump({"base": "main"}, f)
        return root

    def page(root, text, at):
        done = subprocess.run([sys.executable, PAGE, "send", "--text-stdin", "--now", str(at), "--test-mail-env", env_file], input=text,
                              cwd=root, env=env, capture_output=True, text=True)
        return done.stdout + done.stderr

    def state(root):
        try:
            return json.load(open(os.path.join(root, ".git", "loop", "notified.json")))
        except (OSError, ValueError):
            return {}

    def rows(root, at):
        return [x for x in state(root).get("page_log", []) if isinstance(x, list) and at - x[0] < H]

    # --- done line 1: an undelivered attempt does not count (BR-DELIVERED-ONLY, BR-RECOUNT, BR-FLOOD-VALUE)
    root = fresh("refused")
    stub["refuse"] = ("bad-",)  # refuse every page of a goal named bad-...
    before = len(posts)
    page(root, checkin(*["bad-%d" % i for i in range(1, 9)]), T0)
    check(len(rows(root, T0)) == 0, "refused attempts leave no row in the hourly page log (%d rows)" % len(rows(root, T0)))
    check(len(posts) - before == 8, "refused attempts do not hold later items: all 8 were tried (%d)" % (len(posts) - before))
    stub["refuse"] = ()
    before = len(posts)
    page(root, checkin(*["bad-%d" % i for i in range(1, 9)]), T0 + 60)
    check(len(posts) - before == 6, "with delivery the cap of 6 still stops the 7th: 6 pages go (%d)" % (len(posts) - before))
    check(len(rows(root, T0 + 60)) == 6, "each delivered page is counted once, not twice, after its refused attempt (%d rows)" % len(rows(root, T0 + 60)))

    # --- one pass, one refused among delivered ones (BR-ONE-ENTRY)
    root = fresh("mixed")
    stub["refuse"] = ("bad-goal",)
    page(root, checkin("good-1", "bad-goal", "good-2"), T0)
    stub["refuse"] = ()
    check(len(rows(root, T0)) == 2, "a refused page removes only its own row, not a delivered page's (%d rows)" % len(rows(root, T0)))

    # --- done line 2: the page held longest goes first (BR-OLDEST-FIRST via BR-WAIT-IN-PAGE)
    root = fresh("oldest")
    page(root, checkin("d1"), T0)
    page(root, checkin("d1", "d2", "d3", "d4", "d5", "d6"), T0 + 1000)
    page(root, checkin("d1", "d2", "d3", "d4", "d5", "d6", "h1"), T0 + 1100)
    page(root, checkin("d1", "d2", "d3", "d4", "d5", "d6", "h2", "h1"), T0 + 1200)
    before = len(posts)
    page(root, checkin("n1", "h2", "h1", "d1", "d2", "d3", "d4", "d5", "d6"), T0 + 3700)
    sent = posts[before:]
    check(len(sent) == 1 and "h1" in sent[0].get("subject", ""), "with one slot free the page held longest goes first, not the newer one listed before it (%s)" % [p.get("subject", "")[:30] for p in sent])

    # --- BR-RETRY-BOUND: with undelivered attempts uncounted, a failing send is still retried at most TRIES (3) times
    # in a row, then waits: ten passes in a row with a refused page, and with a send killed before it reaches the mail service (budget)
    def attempts(root, goal, extra, passes=10):
        n = 0
        for i in range(passes):
            done = subprocess.run([sys.executable, PAGE, "send", "--text-stdin", "--now", str(T0 + 40 * i), "--test-mail-env", env_file], input=checkin(goal),
                                  cwd=root, env=dict(env, **extra), capture_output=True, text=True)
            n += (done.stdout + done.stderr).count("not sent (")
        return n

    stub["refuse"] = ("bad-",)
    got = attempts(fresh("retry-refused"), "bad-retry", {})
    stub["refuse"] = ()
    check(got <= 3, "ten passes with a refused page make at most 3 attempts (%d)" % got)
    got = attempts(fresh("retry-budget"), "slow-retry", {"LOOP_PAGE_ITEM_KILL": "0.01"})
    check(0 < got <= 3, "ten passes with a send killed before it reaches the mail service make at most 3 attempts (%d)" % got)

    # --- a bad `wait` value in the state does not stop the page pass (BR-WAIT-IN-PAGE)
    root = fresh("odd")
    os.makedirs(os.path.join(root, ".git", "loop"), exist_ok=True)
    with open(os.path.join(root, ".git", "loop", "notified.json"), "w") as f:
        json.dump({"page": {"needs:odd-goal:asks: ok?; options: \"go\" / \"stop\"; recommended: go [none]": {"wait": "not a number"}, "needs:future:x": {"wait": 9e18}}}, f)
    before = len(posts)
    page(root, checkin("odd-goal", "odd-two"), T0)
    check(len(posts) - before == 2, "a wait value that is not a number does not stop the page pass (%d pages)" % (len(posts) - before))

server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
