#!/usr/bin/env python3
"""The page mail's compose and send, moved out of page.py (which has no bytes to spare): the page is made from its model, scanned on FIVE units
(subject, body, the HTML part, the attachment and the attachment as a reader sees it) with leak() over all of them, and staged for the killable child.
A refused full page falls back to the bare page (no attachment); a compose error or a refused bare page holds. A failed SEND never becomes a bare page."""
import hashlib
import html as htmllib
import json
import os
import re
import subprocess
import sys
import time
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mail_html  # noqa: E402
import notify_gate as gate  # noqa: E402
import page_text  # noqa: E402

NAME, KIND = "page-email.html", "text/html"
plain = lambda h: htmllib.unescape(re.sub(r"<[^>]*>", " ", h))  # tags to a space, entities decoded


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def valid(att):
    """The attachment dict of a staged file, or None: only a fixed name and type with a text body."""
    ok = isinstance(att, dict) and att.get("name") in (NAME, "hourly-email.html") and att.get("type") == KIND and isinstance(att.get("text"), str)
    return {"name": att["name"], "type": KIND, "text": att["text"]} if ok else None


def compose(root, slug, action, qa, repo, count, mail, values, first=None, now=None):
    """(subject, body, html, attachment text) scanned and ready, or None when the mail is held. An error while composing the full page, or a scan that holds it, falls to the bare page (no attachment, scanned the same way); the mail is held only when the bare page also fails to compose or its scan holds."""
    for bare in (False, True):
        try:
            subject, body = page_text.build(root, slug, action, qa, repo, count, bare, first, now)
            attach = "" if bare else mail_html.render("page", page_text.model(root, slug, action, qa, repo, count, first, now))
        except Exception:  # noqa: BLE001 - an error composing the full page falls to the bare page; one in the bare page holds the mail (nothing staged, nothing sent)
            continue
        html = mail.rounds.to_html(body)
        units = dict(subject=subject, body=body, page=html, attachment=attach, attachment_text=plain(attach))
        if not (gate.outgoing_refusal(units) or page_text.leak(" ".join(units.values()), values, root)):
            return subject, body, html, attach
    return None


def send(stage, qa, parts, root, to, lk, ans, test, script, kill):
    """The staged file and the killable child: the child's last RESULT word ('timeout' when it overran)."""
    subject, body, html, attach = parts
    data = json.dumps({"subject": subject, "text": body, "html": html, "attachment": {"name": NAME, "type": KIND, "text": attach} if attach else None}).encode()
    name = os.path.join(stage, "%s-%d.json" % (qa, int(time.time() * 1000)))
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        cmd = [sys.executable, script, "one", "--root", root, "--file", name, "--sha", sha(data), "--to-sha", sha(to), "--lkey", lk, "--ans", ans]
        test and cmd.extend(["--test-mail-env", test])
        try:
            done = subprocess.run(cmd, capture_output=True, text=True, timeout=kill, stdin=subprocess.DEVNULL)
            return (done.stdout.strip().splitlines() or ["RESULT stop"])[-1].replace("RESULT ", "")
        except subprocess.TimeoutExpired:
            return "timeout"
    finally:
        os.path.exists(name) and os.remove(name)


if __name__ == "__main__":
    print(__doc__)
