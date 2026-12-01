#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-release/scripts/review.py skills/workflow-release/scripts/mail_hold.py skills/workflow-monitoring/scripts/notify_gate.py skills/workflow-monitoring/scripts/notify.py skills/workflow-delivery/scripts/private.py skills/workflow-health/scripts/mail.py
"""review-mail-scan: the report mail of review.py passes the same private-name scan and hold as the page and hourly mail. A fake name planted in
the subject, the body or only the page copy is held and not sent, and the name is in no printed line; a scan that cannot run (no names list, an
unusable one, a gate that does not load, an odd answer, a scan past its limit) holds too; a clean report goes once, to mail.env's DIGEST_TO, whatever
DIGEST_TO the process environment holds. Fake names, a temp HOME and mail.env and a local stub for the sender only: no real mail, no real list."""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
SCRIPTS = os.path.join(top, "skills", "workflow-release", "scripts")
OWNER, OTHER, FAKE = "owner.fixture@example.test", "intruder.fixture@example.test", "zebrafoo"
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

with tempfile.TemporaryDirectory() as tmp:
    names, env_file, repo = os.path.join(tmp, "names.txt"), os.path.join(tmp, "mail.env"), os.path.join(tmp, "repo")
    os.makedirs(repo)
    base = dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOOP_MAIL_ENV=env_file, LOOP_SCHEDULE_HOME=os.path.join(tmp, "sched"), LOOP_PRIVATE_NAMES=names,
                DIGEST_MAIL_API="http://127.0.0.1:%d" % server.server_address[1], DIGEST_MAIL_RETRY_SECONDS="0")
    for key in ("DIGEST_TO", "DIGEST_FROM", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_EMAIL_TOKEN", "LOOP_ROLE"):
        base.pop(key, None)

    def mailenv(to=OWNER):
        with open(env_file, "w") as f:
            f.write("%sDIGEST_FROM=loop@mail.example.test\nCLOUDFLARE_ACCOUNT_ID=acct-fixture\nCLOUDFLARE_EMAIL_TOKEN=cf-token-fixture-7Q2\n" % ("DIGEST_TO=%s\n" % to if to else ""))
        os.chmod(env_file, 0o600)

    def listing(text, raw=None):
        if text is None:
            os.path.exists(names) and os.remove(names)
        else:
            with open(names, "wb") as f:
                f.write(raw if raw is not None else text.encode())

    def email(subject, text, setup="", extra=None):
        """review.email in a fresh process: (return value, printed text, posts it caused)."""
        before = len(posts)
        code = "import sys; sys.path.insert(0, %r); import review, mail_hold\n%sprint('RET ' + repr(review.email(%r, %r, %r)))" % (SCRIPTS, setup, repo, subject, text)
        done = subprocess.run([sys.executable, "-c", code], cwd=repo, env=dict(base, **(extra or {})), capture_output=True, text=True)
        ret = next((l[4:] for l in done.stdout.splitlines() if l.startswith("RET ")), "<no result: %s>" % done.stderr[-200:])
        return eval(ret) if ret.startswith(("'", '"')) else ret, done.stdout + done.stderr, posts[before:]

    mailenv()
    listing(FAKE + "\n")
    clean = "Release v1.0.0: all gates passed."
    why, out, got = email("Release v1.0.0", clean)
    check(why == "" and len(got) == 1 and got[0].get("to") == OWNER, "a clean report is posted once, to mail.env's DIGEST_TO")
    why, out, got = email("Release v1.0.0", "Notes: thanks to %s for the fix." % FAKE.upper())
    check(why.startswith("EMAIL held") and not got and FAKE not in why.lower() and FAKE not in out.lower(), "a fake name planted in the body is held, nothing is posted and the name is in no printed line")
    why, out, got = email("Release %s" % FAKE, clean)
    check(why.startswith("EMAIL held") and "subject" in why and not got and FAKE not in (why + out).lower(), "a fake name planted in the subject is held and the place is named, not the word")
    listing("<pre>\n")
    why, out, got = email("Release v1.0.0", clean)
    check(why.startswith("EMAIL held") and "refused the report at body." in why and "could not run" not in why and not got, "a name found only in the page copy is still held (the scan covers all three units) and prints the place body")
    listing(FAKE + "\n")
    why, out, got = email("Release v1.0.0", "Thanks %s" % FAKE)
    check("refused the report at body" in why and "could not run" not in why, "a hit through the real gate gives the hit line, not the could-not-run line")
    check("Nothing was mailed" in why and "check the report file and the release notes" in why and "Fix: mail" not in why, "the held line says nothing was mailed and names what to check, with no resend hint")
    # a scan that cannot run holds (fail closed)
    listing(None)
    why, out, got = email("Release v1.0.0", clean)
    check(why.startswith("EMAIL held") and "could not run" in why and not got, "no names list holds the mail with the could-not-run line")
    listing(None, raw=b"\xff\xfe\x00 not utf8 \xc3\x28\n")
    why, out, got = email("Release v1.0.0", clean)
    check(why.startswith("EMAIL held") and "could not run" in why and not got, "an unusable names list holds the mail with the could-not-run line")
    listing(FAKE + "\n")
    why, out, got = email("Release v1.0.0", clean, setup="mail_hold.GATE = %r\n" % os.path.join(tmp, "no-such-gate.py"))
    check(why.startswith("EMAIL held") and "could not run" in why and not got, "a gate that does not load holds the mail")
    odd = os.path.join(tmp, "odd_gate.py")
    for what, answer in (("a non-string answer", "None"), ("an answer for a scan past its limit", "'the private-name scan could not run: past its limit'")):
        with open(odd, "w") as f:
            f.write("def outgoing_refusal(units, strict=True):\n    return %s\n" % answer)
        why, out, got = email("Release v1.0.0", clean, setup="mail_hold.GATE = %r\n" % odd)
        check(why.startswith("EMAIL held") and "could not run" in why and not got, "%s from the gate holds the mail" % what)
    listing("# only a comment\n")
    why, out, got = email("Release v1.0.0", clean)
    check(why == "" and len(got) == 1, "a names list holding only comments passes, as it does for the page and hourly mail")
    # the recipient
    listing(FAKE + "\n")
    why, out, got = email("Release v1.0.0", clean, extra={"DIGEST_TO": OTHER})
    check(len(got) == 1 and got[0].get("to") == OWNER, "a different DIGEST_TO in the process environment cannot change the recipient")
    mailenv(to="")
    why, out, got = email("Release v1.0.0", clean, extra={"DIGEST_TO": OTHER})
    check(not got and why != "", "with no DIGEST_TO in mail.env, the environment's address is never mailed")
    mailenv()
    # what promote prints
    src = open(os.path.join(SCRIPTS, "review.py"), encoding="utf-8").read()
    line = next(l.strip() for l in src.splitlines() if 'print("EMAILED %s"' in l)
    shown = lambda why: eval(line[len("print("):-1], {}, dict(tag="v1.0.0", why=why, path="/p/report.md"))
    held_line = "EMAIL held, not mailed: the scan"
    check(shown("") == "EMAILED v1.0.0" and shown(held_line) == held_line and shown("no mail.env") == "EMAIL not sent: no mail.env. Fix: mail /p/report.md",
          "promote prints a held mail as it is (no Fix: mail hint), a mailed one as before and every other reason as before")
    # size and shape
    check(os.path.getsize(os.path.join(SCRIPTS, "review.py")) < 20480 and os.path.getsize(os.path.join(SCRIPTS, "mail_hold.py")) < 20480, "review.py and mail_hold.py stay under the size cap")
    helped = subprocess.run([sys.executable, os.path.join(SCRIPTS, "mail_hold.py"), "--help"], capture_output=True, text=True, env=base)
    check(helped.returncode == 0 and "private-name scan" in helped.stdout, "mail_hold.py runs alone with --help")
server.shutdown()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
