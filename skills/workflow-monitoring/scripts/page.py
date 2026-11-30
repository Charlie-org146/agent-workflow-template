#!/usr/bin/env python3
"""A one page mail within 5 minutes for anything that waits on the owner (BOARD-4, MON-5).

usage: page.py send [--root DIR] [--now EPOCH] [--text-stdin]   page each Needs you item; a reminder after 2 hours, at most 3 mails
                                                                  per item; an answered item sends none; a refused page is held

Off unless `notify_email` is true in this machine's flow file (never read here beyond that one switch). The mail goes only to
the address in mail.env, through notify.py's own sender, after the private-name scan and the checks in leak(); a page
that fails them is held (a bare fallback page that names no goal is tried instead, and a refusal of that too holds it).
The mailbox tick (every 120 s) runs this on the check-in it just drew; notify.py leaves Needs you items to this script.
State per item is kept under "page" in <git common dir>/loop/notified.json, written under a lock.
"""
import argparse
import os
import re
import sys
import textwrap
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_board as lb  # noqa: E402
import mailbox  # noqa: E402
import notify  # noqa: E402
import notify_gate as gate  # noqa: E402

EVERY, MOST, HOLD_EVERY, HOLD_TRIES = 7200, 3, 1800, 3
HOME = re.compile(r"/(?:Users|home)/\S+|[A-Za-z]:\\(?:Users)\\\S+|flow\.json")
TOKEN = re.compile(r"\b(?:ghp_|sk-|xox[a-z]-)\w+|\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{24,}\b")


def leak(text, values=()):
    """What must not go out: a home path, a flow-file mention, a token, or a mail.env value (8 or more characters)."""
    low = text.lower()
    hit = HOME.search(text) or TOKEN.search(text) or next((v for v in values if len(v) >= 8 and v.lower() in low), None)
    return "a path, token or secret value" if hit else ""


def wrap(label, text, lines=None):
    rows = textwrap.wrap("%s %s" % (label, text), 60, subsequent_indent="  ") or [label]
    return rows if lines is None or len(rows) <= lines else rows[:lines - 1] + [rows[lines - 1][:56] + " ..."]


def parts(action):
    """(question, background) from a Needs you item: its words up to `options:`, and the rest of its sentences."""
    head = re.split(r"\s*(?:;\s*)?(?:options?|recommended):", re.sub(r"\s*\[[^\[\]]*\]\s*$", "", action), maxsplit=1, flags=re.I)[0]
    first, _, rest = head.partition(". ")
    return first.strip() or action[:120], rest.strip()


def goal_note(root, slug):
    """(title, first paragraph) of the goal file, or empty ones."""
    try:
        with open(os.path.join(root, ".loop", "goals", slug + ".md"), encoding="utf-8") as handle:
            rows = [x.strip() for x in handle.read().split("\n")]
    except OSError:
        return "", ""
    body = [x for x in rows if x and not x.startswith(("#", "-", "<!--"))]
    return next((x.lstrip("# ") for x in rows if x.startswith("#")), ""), body[0] if body else ""


def compose(folder, root, key, slug, action, repo, count):
    """The page text and subject; the pending record a reply resolves is written like mailbox.compose does."""
    words, rec = mailbox.options("needs you", action)
    question, extra = parts(action)
    title, note = goal_note(root, slug)
    risky = bool(mailbox.RISKY.search(action))
    qa = mailbox.qid(key)
    pending = mailbox.read_json(os.path.join(folder, "mailbox.json"))
    pending[qa] = {"slug": slug, "kind": "needs you", "options": words, "recommended": rec, "risky": risky, "action": action[:300], "key": key}
    mailbox.write_json(os.path.join(folder, "mailbox.json"), pending)
    opts = [x for i, w in enumerate(words, 1) for x in wrap("%d." % i, w[:100] + (" (recommended)" if i - 1 == rec else ""))]
    reply = ("Reply to this mail with your own words (a number is refused here): <what you want>" if risky
             else "Reply to this mail with: %d" % (rec + 1))
    sess = 'Or in the operation session: operate.py send %s "%s"' % (slug, words[rec][:60])
    back = wrap("", " ".join(t for t in (extra, note) if t), 5) if extra or note else []
    note_lines = ["Reminder %d of %d (waiting)." % (count + 1, MOST) + (" Last reminder." if count + 1 == MOST else "")] if count else []
    body = note_lines + ["Goal: %s" % slug] + wrap("Task:", title or slug) + wrap("Question:", question) + ["Options:"] + opts + [
        "Type:"] + wrap("", reply) + wrap("", sess) + ["Background:"] + (back or ["(none)"]) + ["", "Repo: %s. Question id: %s" % (repo, qa)]
    pre = "Reminder %d of %d: " % (count + 1, MOST) if count else ""
    return "\n".join(body) + "\n", "%sPage: %s needs you [%s]" % (pre, slug, qa)


def update(path, change):
    """Reload notified.json under the lock, apply change(page_map), write it back."""
    got = gate.lock(path)
    try:
        state = notify.read_json(path)
        change(state.setdefault("page", {}))
        gate.write(path, state)
    finally:
        got and gate.unlock(path)


def answered(root, key):
    """mailbox.cmd_reply: the owner answered this item, so no reminder follows."""
    path = os.path.join(lb.loop_dir(root), "notified.json")
    key and update(path, lambda page: page.get(key) and page[key].update(state="answered"))


def due(entry, now):
    """send, or why not: None when nothing is due."""
    if entry is None:
        return "first"
    state = entry.get("state")
    if state == "answered":
        return None
    if state == "held":
        return "held" if entry.get("tries", 0) < HOLD_TRIES and now - entry.get("last", 0) >= HOLD_EVERY else None
    return "again" if entry.get("count", 0) < MOST and now - entry.get("last", 0) >= EVERY else None


def run(root, text, now=None):
    if not notify.enabled():
        return 0
    now = now or time.time()
    folder = lb.loop_dir(root)
    path = os.path.join(folder, "notified.json")
    found = notify.events(root, text)
    told = {slug for _, kind, slug, _ in found if kind in ("stopped", "past ETA")}
    items = {k: (s, a) for k, kind, s, a in found if k.startswith("needs:") and kind in ("needs you", "covered") and s not in told}
    update(path, lambda page: [page.pop(k) for k in [k for k in page if k not in items]])  # gone from Needs you: closed
    page = notify.read_json(path).get("page", {})
    todo = [(k, due(page.get(k), now)) for k in items]
    todo = [(k, why) for k, why in todo if why]
    if not todo:
        return 0
    secrets, why = notify.load_env()
    if secrets is None:
        notify.say("%d item(s) wait, not paged: no usable mail.env on this machine (%s)" % (len(todo), why))
        return 0
    os.environ.update(secrets)
    mail = notify.mailer()
    try:
        mode, host, port, wait, api = mail.settings(root)
        if mode == "off":
            raise mail.Stop("MAIL_OFF", "digest_mail is off in .loop/config.json")
        keys = mail.secrets(mode, False)
    except mail.Stop as stop:
        notify.say("%d item(s) wait, not paged: %s (%s)" % (len(todo), stop.text, stop.code))
        return 0
    values, repo = list(secrets.values()), os.path.basename(os.path.abspath(root))
    for key, why in todo:
        slug, action = items[key]
        entry = page.get(key) or {}
        count, first = (entry.get("count", 0) if why != "held" else 0), int(entry.get("first") or now)
        lkey = "%s@%d#%d" % (key, first, count + 1)  # one ledger key per mail of one cycle of one item
        got = mailbox.claim(folder, lkey, notify.flow_path(), root)
        if got != True:  # noqa: E712 - claim answers True, "sent" or "budget"
            if got == "sent":
                update(path, lambda p, k=key, n=count: p.__setitem__(k, {"count": n + 1, "last": now, "state": "open", "first": now}))
            else:
                notify.say("not paged %s: the send budget is spent; tried again on the next tick" % slug)
            continue
        body, subject = compose(folder, root, key, slug, action, repo, count)
        refused = gate.outgoing_refusal({"subject": subject, "body": body, "page": mail.rounds.to_html(body)}) or leak(subject + body, values)
        fallback = False
        if refused:  # a bare page naming no goal; it passes the same scan or the item is held
            body, subject, fallback = "An item waits on you. Open the operation session and read its check-in.\n", "Page: an item needs you", True
            if gate.outgoing_refusal({"subject": subject, "body": body, "page": mail.rounds.to_html(body)}):
                mailbox.claim(folder, lkey, notify.flow_path(), root, release=True)
                gate.drop_pending(folder, mailbox.qid(key))
                tries = (page.get(key) or {}).get("tries", 0) + 1
                update(path, lambda p, k=key, t=tries, f=first: p.__setitem__(k, {"state": "held", "tries": t, "last": now, "count": 0, "first": f}))
                notify.say("held a page for %s: the private scan or a leak check refused it (nothing was sent)" % slug)
                continue
        update(path, lambda p, k=key, n=count: p.__setitem__(k, {"count": n, "last": now, "state": "mailing", "first": (p.get(k) or {}).get("first", now)}))
        try:
            outcome, detail, _ = mail.deliver(mode, keys, subject, body, mail.rounds.to_html(body), (host, port, wait, api))
        except Exception as err:  # noqa: BLE001 - maybe mid-send: kept, never sent twice
            outcome, detail = "unknown", type(err).__name__
        sent = outcome not in ("refused", "unknown")
        update(path, lambda p, k=key, n=count, o=outcome: p.__setitem__(k, {"count": n + (o == "ok"), "last": now, "state": "open" if o != "refused" else "held",
                                                                           "first": (p.get(k) or {}).get("first", now), "tries": 1}))
        notify.say(("sent %spage for %s" % ("a bare " * fallback, slug)) if sent else "page for %s: %s (%s)" % (slug, detail, outcome))
    return 0


def main():
    top = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    top.add_argument("cmd", choices=["send"])
    top.add_argument("--root", default=".")
    top.add_argument("--now", type=float)
    top.add_argument("--text-stdin", action="store_true")
    args = top.parse_args()
    args.root = os.path.abspath(args.root)
    text = sys.stdin.read() if args.text_stdin else ""
    return run(args.root, text, args.now)


if __name__ == "__main__":
    sys.exit(main())
