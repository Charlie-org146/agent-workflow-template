"""The hourly email: the whole picture of releases, tasks and goals, once per hour, to the owner's one address (page.py's address, scan and send)."""
import html as htmllib
import json
import os
import re
import stat
import subprocess
import sys
import time
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_board as lb  # noqa: E402
import email_model  # noqa: E402
import mail_template  # noqa: E402
import mailbox  # noqa: E402
import notify  # noqa: E402
import notify_gate as gate  # noqa: E402
import page  # noqa: E402  BR-DEPEND: the address, env, hash, update and send are page.py's
from page_text import leak, stage_dir, wrap  # noqa: E402

KILL, KEEP = 25, 48
HELD = "Hourly summary held: read the check-in in the operation session."
# hourly-ticks.log: one line per run, "<UTC time> hourly <outcome> <CODE>", constants only (no name, address, subject, text or path).
# `failed SEND_UNKNOWN` does not mean the mail was not sent: a killed send that took its claim is counted sent by the state below,
# so later hours read QUIET_ALREADY_SENT; the line only refuses to claim a send it cannot prove. A run killed from outside cannot log.
KINDS = ("STOP", "BUDGET", "STUCK", "TIMEOUT")


def _end(ran, root, now, outcome, code):
    ran["done"] = 1
    who, nofollow = getattr(os, "getuid", None), getattr(os, "O_NOFOLLOW", None)  # neither exists on Windows: the file could not be shown to be ours and no link, so no line is written (fails closed)
    try:
        if not who or not nofollow:
            return 0
        folder = lb.loop_dir(root)
        os.makedirs(folder, 0o700, exist_ok=True)
        fd = os.open(os.path.join(folder, "hourly-ticks.log"), os.O_WRONLY | os.O_APPEND | os.O_CREAT | nofollow | getattr(os, "O_NONBLOCK", 0), 0o600)
        try:
            info = os.fstat(fd)
            if stat.S_ISREG(info.st_mode) and info.st_uid == who() and info.st_nlink == 1:  # never a link to another file, a pipe or a folder
                os.write(fd, ("%s hourly %s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)), outcome, code)).encode())
        finally:
            os.close(fd)
    except Exception:  # noqa: BLE001 - the log never stops or changes an email
        pass
    return 0


def _out(ran):
    """The send result wins; then the body: a held body that went is `held`, a Nothing-changed body is SENT_UNCHANGED."""
    result = ran.get("result")
    if result is None:
        return "failed", "TICK_EXCEPTION"
    kind = re.sub(r"\W", "", result).upper()
    if result == "unknown":
        return "failed", "SEND_UNKNOWN"
    if result == "sent":
        return "sent", "SENT_ELSEWHERE"
    if result == "ok":
        return ("held", ran["why"]) if ran.get("why") else ("sent", "SENT_UNCHANGED" if ran.get("unchanged") else "SENT_OK")
    return "failed", "SEND_ERROR_" + (kind if kind in KINDS else "OTHER")


def summary(text, since, now, root=".", test=None, missed=0, units=None):
    """(subject, body) of the hourly email; `units` is filled with each section's text for the private-name scan."""
    return email_model.hourly(text, now, root, test, units, missed, since)[:2]


def tick(root, text, test=None, now=None):
    """Called by the slow pass (detached, never in the page tick's time): at most one email per UTC hour bucket."""
    now, ran = now or time.time(), {}
    try:
        return _tick(root, text, test, now, ran)
    except BaseException:
        ran.get("done") or _end(ran, root, now, *_out(ran))
        raise


def _tick(root, text, test, now, ran):
    if not notify.enabled():
        return _end(ran, root, now, "quiet", "QUIET_OFF")
    if "Coming up" not in (text or ""):
        return _end(ran, root, now, "quiet", "QUIET_NO_CHECKIN")
    page.clean_env(test)
    folder = lb.loop_dir(root)
    path = os.path.join(folder, "hourly.json")
    secrets, why = notify.load_env()
    to = (secrets or {}).get("DIGEST_TO", "")
    secret = (secrets or {}).get("CLOUDFLARE_EMAIL_TOKEN") or (secrets or {}).get("DIGEST_SMTP_PASSWORD") or ""
    if secrets is None or not page.ADDR.fullmatch(to) or not secret:
        notify.say("hourly email not sent: no usable mail.env here")
        return _end(ran, root, now, "held", "HELD_NO_MAIL_ENV")
    bucket = int(now // 3600)
    lk = "hr@" + page.hkey(secret, "hourly:%d" % bucket)  # BR-PRUNE: the domain prefix keeps it apart from page keys
    try:
        held, ledger, before = mailbox.ledger(folder, root)[0], os.path.join(folder, "mail-ledger.json"), notify.read_json(path).get("sent_bucket")
        sent = held.get("sent", {})
        shared = mailbox.machines.shared(root)
        if not isinstance(sent, dict) or not held and (shared and before or not shared and os.path.exists(ledger) and os.path.getsize(ledger) > 2):
            raise ValueError  # the local file does not read, or the shared ledger answers empty after we sent before
    except Exception:  # noqa: BLE001 - BR-LEDGER-FAIL: an unreadable ledger holds the email (fail closed)
        notify.say("hourly email held: the shared ledger is not readable")
        return _end(ran, root, now, "held", "HELD_LEDGER_UNREADABLE")
    state = notify.read_json(path)
    if state.get("sent_bucket") == bucket:  # the tick's own guard: this hour went out, whatever the ledger says (a wiped ledger file cannot make a second email)
        return _end(ran, root, now, "quiet", "QUIET_ALREADY_SENT")
    if lk in sent:
        return _end(ran, root, now, "quiet", "QUIET_LEDGER_HAS_HOUR")
    if (state.get("failed") or {}).get("bucket") == bucket and state["failed"].get("tries", 0) >= 2:
        return _end(ran, root, now, "quiet", "QUIET_RETRIES_DONE")
    last = int(state.get("sent_bucket", bucket))
    missed = max(0, min(bucket - last - 1, 24)) if state.get("sent_bucket") else 0
    since = state.get("sent_at", 0)
    units, attach = {}, ""
    try:
        subject, body, attach, view = email_model.hourly(text, now, root, test, units, missed, since)
        digest, full = page.sha(view), True  # the hash is over the model's data fields only: no clock-derived value, no layout word
    except Exception as err:  # noqa: BLE001 - a template that disagrees (Refused) or any compose error: the bare held line, no hash stored, only the class name is printed
        notify.say("hourly email held: %s" % (err if isinstance(err, mail_template.Refused) else type(err).__name__))
        subject, body, units, digest, full = "Hourly summary held", HELD + "\n", {}, "", False
        ran["why"] = "HELD_TEMPLATE" if isinstance(err, mail_template.Refused) else "HELD_COMPOSE_ERROR"
    if full and state.get("hash") == digest and not missed:
        ran["unchanged"] = 1
        stamp = time.strftime("%H:%M", time.localtime(since))
        subject, body, full, attach = "📊 [%s] %s · nothing changed" % (os.path.basename(os.path.abspath(root)), time.strftime("%H:00", time.localtime(now))), "Nothing changed since %s.\n" % stamp, False, ""
    mail = notify.mailer()
    values = list(secrets.values()) + [to.partition("@")[0]]
    html = mail.rounds.to_html(body)
    plain = lambda h: htmllib.unescape(re.sub(r"<[^>]*>", " ", h))  # tags to a space, entities decoded: the attachment as a reader sees it
    places = gate.outgoing_refusal(dict(units, subject=subject, body=body, page=html, attachment=attach, attachment_text=plain(attach)))  # one unit per section: the refusal names the place, never the word
    if places or leak(" ".join((subject, body, html, attach, plain(attach))), values, root):
        notify.say("hourly email held: the private scan refused %s" % (places or "a path, token or secret value"))
        subject, body, full, attach = "Hourly summary held", HELD + "\n", False, ""
        ran["why"], ran["unchanged"] = "HELD_PRIVATE_SCAN", 0
        html = mail.rounds.to_html(body)
        if gate.outgoing_refusal({"subject": subject, "body": body, "page": html, "attachment": "", "attachment_text": ""}):
            notify.say("hourly email held: the private scan refused it and the bare line (nothing was sent)")
            return _end(ran, root, now, "held", "HELD_BARE_REFUSED")
    stage = stage_dir(folder)
    if stage is None:
        notify.say("hourly email held: the page folder is not a private directory of ours")
        return _end(ran, root, now, "held", "HELD_STAGE_FOLDER")
    data = json.dumps({"subject": subject, "text": body, "html": html, "attachment": {"name": "hourly-email.html", "type": "text/html", "text": attach} if attach else None}).encode()
    name = os.path.join(stage, "hourly-%d.json" % int(time.time() * 1000))
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        cmd = [sys.executable, os.path.join(HERE, "page.py"), "one", "--root", root, "--file", name, "--sha", page.sha(data), "--to-sha", page.sha(to), "--lkey", lk, "--ans", "ans:hourly-never"]
        test and cmd.extend(["--test-mail-env", test])
        try:
            done = subprocess.run(cmd, capture_output=True, text=True, timeout=float(os.environ.get("LOOP_HOURLY_KILL") or KILL))
            result = (done.stdout.strip().splitlines() or ["RESULT stop"])[-1].replace("RESULT ", "")
        except subprocess.TimeoutExpired:  # a killed send that took its claim may have sent: unknown, not failed
            result = "unknown" if lk in mailbox.ledger(folder, root)[0].get("sent", {}) else "timeout"
    finally:
        os.path.exists(name) and os.remove(name)
    ran["result"] = result
    ok = result in ("ok", "unknown")

    def settle(s):
        if ok:
            s.update(sent_at=now, sent_bucket=bucket, **({"hash": digest} if full else {}))
            s.pop("failed", None)
        elif result != "sent":
            fail = s.get("failed") if (s.get("failed") or {}).get("bucket") == bucket else {}
            s["failed"] = {"bucket": bucket, "tries": fail.get("tries", 0) + 1, "reason": re.sub(r"\W", "", result)[:12]}  # BR-MISSED: retried once, then left
    page.update(path, settle)
    for key, value in list(sent.items()):  # BR-PRUNE: past 48 hours
        stamp = str(value).rstrip("!").rpartition("@")[2]
        if key.startswith("hr@") and stamp.isdigit() and now - int(stamp) > KEEP * 3600:
            try:
                mailbox.claim(folder, key, notify.flow_path(), root, release=True)
            except Exception:  # noqa: BLE001 - a prune that fails waits for the next hour
                break
    notify.say("hourly email %s" % ("sent" if ok else "already sent elsewhere" if result == "sent" else "not sent (%s)" % result))
    return _end(ran, root, now, *_out(ran))


if __name__ == "__main__":
    import argparse
    top = argparse.ArgumentParser()
    top.add_argument("cmd", choices=["tick"])
    top.add_argument("--root", default=".")
    top.add_argument("--now", type=float)
    top.add_argument("--test-mail-env")
    args = top.parse_args()
    sys.exit(tick(os.path.abspath(args.root), sys.stdin.read(), args.test_mail_env, args.now))
