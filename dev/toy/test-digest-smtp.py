#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-health/scripts/mail.py .loop/config.json
"""digest-smtp: the template's mail route is SMTP. The sender settings (workflow-health mail.py, which notify.py, page.py and
hourly.py all go through) read .loop/config.json's digest_mail and select "smtp" with the Gmail host and TLS port. Reads no
mail.env, no secret and sends nothing. An optional argument names another root to check (the toy's red proof uses a copy that
still says cloudflare)."""
import json
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else top
sys.path.insert(0, os.path.join(top, "skills", "workflow-health", "scripts"))
for name in list(os.environ):
    if name.startswith("DIGEST_") or name.startswith("CLOUDFLARE_"):
        os.environ.pop(name)
import mail  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


try:
    mode, host, port, _, _ = mail.settings(root)
except mail.Stop as err:
    mode, host, port = "stop", str(err), 0
cfg = json.load(open(os.path.join(root, ".loop", "config.json")))
check(cfg.get("digest_mail") == "smtp", "the config's digest_mail is smtp (%s)" % cfg.get("digest_mail"))
check(mode == "smtp", "the mail route the senders select is smtp (%s)" % mode)
check(host == "smtp.gmail.com" and port == 465, "the smtp route uses smtp.gmail.com on 465 (%s %s)" % (host, port))
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
