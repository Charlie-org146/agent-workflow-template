#!/usr/bin/env python3
"""A one page mail within 5 minutes for anything that waits on the owner (BOARD-4, MON-5).

usage: page.py send [--root DIR] [--now EPOCH] [--text-stdin] [--test-mail-env FILE]   page each Needs you item of a check-in text
       page.py tick | rest | status [--root DIR]   the mailbox tick's work, the old tick work run apart, the interval and held pages
       page.py one ...                            internal: the claim and the send of one page, in a process that can be killed

Off unless `notify_email` is true in the flow file. A page goes only to DIGEST_TO in mail.env (read through notify.load_env; the
environment cannot choose the address or the file), after the private-name scan and leak() passed on exactly the bytes sent. A
reminder follows after 2 hours, at most 3 mails per item; an answered item sends none; a refused page becomes a bare page or is held.
State is `page` in notified.json under its lock. Shared ledger keys are HMAC hashes, never item text."""
import argparse
import hashlib
import hmac
import json
import os
import re
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_board as lb  # noqa: E402
import mailbox  # noqa: E402
import notify  # noqa: E402
import notify_gate as gate  # noqa: E402
from page_text import MOST, build, day_of, leak, pending_change, stage_dir, sweep  # noqa: E402

EVERY, HELD, TRIES, FLOOD, GONE = 7200, 1800, 3, 6, 86400
SOURCE, START, KILL, LOCK, FULL = 5, 5, 20, 3, 90  # BR-TICK-300: the tick is cut at SOURCE+START+KILL+3*LOCK = 39 s in a 40 s interval
ADDR = re.compile(r"[^\s,;<>@]+@[^\s,;<>@]+")


def clean_env(test=None):
    for name in list(os.environ):
        if name.startswith(("DIGEST_", "CLOUDFLARE_")) or name in ("LOOP_MAIL_ENV", "LOOP_SCHEDULE_HOME"):
            if not (test and name in ("DIGEST_MAIL_API", "DIGEST_SMTP_TEST_PORT", "DIGEST_MAIL_RETRY_SECONDS")):
                os.environ.pop(name)
    if test:
        os.environ["LOOP_MAIL_ENV"] = test
    else:
        os.environ["DIGEST_MAIL_RETRY_SECONDS"] = "2"


def hkey(secret, key):
    return hmac.new(secret.encode(), key.encode("utf-8", "surrogatepass"), hashlib.sha256).hexdigest()[:16]


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def items_of(root, text):
    out = {}
    for key, kind, slug, action in notify.events(root, text):
        if key.startswith("needs:") and kind in ("needs you", "covered"):
            body = re.sub(r"\s*\[(?:holds up [^\]]*|blocks nothing)\]\s*$", "", action)  # only the tail the check-in appends: a [..] of the item's own stays
            out["needs:%s:%s" % (slug or "operation", re.sub(r"\d+", "#", body))] = (slug or "operation", action)
    return out


def update(path, change, wait=LOCK):
    if not gate.lock(path, float(os.environ.get("LOOP_LOCK_WAIT") or wait)):
        return False
    try:
        state = notify.read_json(path)
        state["page"] = {k: v for k, v in state["page"].items() if isinstance(v, dict)} if isinstance(state.get("page"), dict) else {}
        change(state)
        gate.write(path, state)
    finally:
        gate.unlock(path)
    return True


def answered(root, asked):
    folder, key, queued = lb.loop_dir(root), asked.get("key"), True
    if asked.get("hash") is not None and asked.get("day") is not None:
        item = [asked["hash"], asked["day"]]
        if not any(mailbox.claim(folder, "ans:%s@%d" % tuple(item), notify.flow_path(), root, free=True) in (True, "sent") for _ in range(3)):
            queued = update(os.path.join(folder, "notified.json"), lambda s: s.setdefault("ans_queue", []).append(item))  # the next tick writes it
            notify.say("the answered marker is queued; the next tick writes it" if queued else "the answered marker could not be written or queued; reply again")
    key and update(os.path.join(folder, "notified.json"), lambda s: s.get("page", {}).get(key, {}).update(state="answered"))
    return queued


def log_first(s, now, isq):
    s["page_log"] = [x for x in s.get("page_log", []) if isinstance(x, list) and now - x[0] < 3600] + [[now, int(isq)]]


def due(entry, now):
    if entry is None:
        return "first"
    if entry.get("state") == "answered":
        return None
    if entry.get("state") == "held":
        return "held" if now - entry.get("last", 0) >= HELD else None
    return "again" if entry.get("count", 0) < MOST and now - entry.get("last", 0) >= EVERY and entry.get("state") != "mailing" else None


def run(root, text, now=None, test=None, full=True):
    if not notify.enabled() or "Coming up" not in (text or ""):
        return 0
    clean_env(test)
    now = now or time.time()
    folder = lb.loop_dir(root)
    path = os.path.join(folder, "notified.json")
    items = items_of(root, text)
    secrets, why = notify.load_env()
    if secrets is None:
        notify.say("%d item(s) wait, not paged: no usable mail.env on this machine (%s)" % (len(items), why))
        return 0
    to = secrets.get("DIGEST_TO", "")
    secret = secrets.get("CLOUDFLARE_EMAIL_TOKEN") or secrets.get("DIGEST_SMTP_PASSWORD") or ""
    if not ADDR.fullmatch(to) or not secret:
        notify.say("not paged: the address or the sender secret in mail.env is not usable")
        return 0

    def settle(state):
        page = state.setdefault("page", {})
        for key in [k for k in page if k not in items]:
            page[key].setdefault("gone", now)
            now - page[key]["gone"] >= GONE and page.pop(key)
        for key in items:
            if now - page.get(key, {}).get("gone", now) >= GONE:
                page.pop(key)  # back after 24 hours away: a new cycle
            page.get(key, {}).pop("gone", None)
    full and update(path, settle)
    ledger = mailbox.ledger(folder, root)[0].get("sent", {})

    def stale(state):
        for entry in state.setdefault("page", {}).values():
            if entry.get("state") == "mailing" and now - entry.get("at", 0) >= 120:
                if entry.get("lk") in ledger:
                    entry.update(state="open", last=entry.get("at", now))
                else:
                    entry.update(state="open", **(entry.get("prev") or {"count": 0, "last": 0}))
    update(path, stale)
    page = {k: v for k, v in notify.read_json(path).get("page", {}).items() if isinstance(v, dict)}
    todo = [(k, w) for k, w in ((k, due(page.get(k), now)) for k in items) if w]
    todo.sort(key=lambda kw: (kw[1] != "first", "options:" not in items[kw[0]][1], page.get(kw[0], {}).get("last", 0)))
    mail = notify.mailer()
    values, repo, t0 = list(secrets.values()), os.path.basename(os.path.abspath(root)), time.time()
    for key, why in todo:
        try:
            if time.time() - t0 > float(os.environ.get("LOOP_PAGE_START") or START):
                break
            slug, action = items[key]
            hk, qa, entry = hkey(secret, key), mailbox.qid(key), page.get(key)
            recent = [t if isinstance(t, list) else [t, 1] for t in notify.read_json(path).get("page_log", [])]
            recent = [t for t in recent if now - t[0] < 3600]
            isq = bool(re.search(r"options?:", action, re.I))
            firstish = entry is None or not entry.get("logged")  # a held item was counted when it was held
            if firstish and (len(recent) >= FLOOD or not isq and sum(1 for t in recent if not t[1]) >= FLOOD - 2):
                notify.say("held a new item (%s): more than %d first pages in an hour" % (qa, FLOOD))
                continue
            day = entry["day"] if entry and "day" in entry else day_of(ledger, hk, now)
            count = (entry or {}).get("count", 0)
            subject, body = build(root, slug, action, qa, repo, count)
            html = mail.rounds.to_html(body)
            if gate.outgoing_refusal({"subject": subject, "body": body, "page": html}) or leak(subject + body, values, root):
                subject, body = build(root, slug, action, qa, repo, count, bare=True)  # a bare page names no goal and no item
                html = mail.rounds.to_html(body)
                if gate.outgoing_refusal({"subject": subject, "body": body, "page": html}):
                    update(path, lambda s, k=key, d=day, c=count, f=firstish, q=isq: (s.setdefault("page", {}).__setitem__(k, dict(s["page"].get(k, {}), day=d, count=c, state="held", last=now, logged=True)), f and log_first(s, now, q)))
                    notify.say("held a page (%s): the private scan refused it and the bare page (nothing was sent)" % qa)
                    continue
            else:
                words, rec = mailbox.options("needs you", action) if re.search(r"options?:", action, re.I) else ([], 0)
                record = {"slug": slug, "kind": "needs you", "options": words, "recommended": rec, "risky": bool(mailbox.RISKY.search(action)),
                          "action": action[:300], "key": key, "hash": hk, "day": day}
                if not pending_change(folder, lambda m, q=qa: m.__setitem__(q, record)):
                    continue  # the pending file is locked: this item waits for the next tick
            stage = stage_dir(folder)
            if stage is None:
                notify.say("held a page (%s): the page folder is not a private directory of ours" % qa)
                continue
            lk, ans = "h%s@%d#%d" % (hk, day, count + 1), "ans:%s@%d" % (hk, day)
            prev = {"count": count, "last": (entry or {}).get("last", 0)}
            reserved = {"day": day, "count": count + 1, "last": now, "state": "mailing", "at": now, "lk": lk, "prev": prev, "tries": (entry or {}).get("tries", 0), "logged": True}

            won = []

            def reserve(s, k=key, r=reserved, first=firstish, q=isq):
                cur = s.setdefault("page", {}).get(k)
                if cur is not None and not due(cur, now):  # the other pass got it first
                    return
                s["page"][k] = dict(cur or {}, **r)
                first and log_first(s, now, q)
                won.append(1)
            if not update(path, reserve) or not won:
                continue
            data = json.dumps({"subject": subject, "text": body, "html": html}).encode()
            name = os.path.join(stage, "%s-%d.json" % (qa, int(time.time() * 1000)))
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                with os.fdopen(fd, "wb") as handle:
                    handle.write(data)
                cmd = [sys.executable, os.path.abspath(__file__), "one", "--root", root, "--file", name, "--sha", sha(data), "--to-sha", sha(to), "--lkey", lk, "--ans", ans]
                test and cmd.extend(["--test-mail-env", test])
                try:
                    done = subprocess.run(cmd, capture_output=True, text=True, timeout=float(os.environ.get("LOOP_PAGE_ITEM_KILL") or KILL))
                    result = (done.stdout.strip().splitlines() or ["RESULT stop"])[-1].replace("RESULT ", "")
                except subprocess.TimeoutExpired:
                    result = "timeout"
            finally:
                os.path.exists(name) and os.remove(name)
            if result == "timeout":
                result = "unknown" if lk in mailbox.ledger(folder, root)[0].get("sent", {}) else "budget"

            def settle_one(s, k=key, r=result, p=prev):
                e = s.get("page", {}).get(k)
                if e is None:
                    return
                if r in ("ok", "unknown", "sent"):
                    e.update(state="open", tries=0, **({"ok_at": now} if r == "ok" else {}))
                elif r == "answered":
                    e.update(state="answered")
                else:
                    tries = e.get("tries", 0) + (r in ("refused", "stop", "stuck"))
                    e.update(state="open", count=p["count"], last=now if tries >= TRIES else p["last"], tries=0 if tries >= TRIES else tries)
            update(path, settle_one)
            notify.say("%s page (%s)" % ({"ok": "sent", "unknown": "may have sent", "sent": "already sent elsewhere:", "answered": "answered, no"}.get(result, "not sent (%s)" % result), qa))
        except Exception as err:  # noqa: BLE001 - one odd item never stops the others
            notify.say("an item stopped the pass (%s); the others go on" % type(err).__name__)
    return 0


def one(args):
    clean_env(args.test_mail_env)
    secrets, _ = notify.load_env()
    out = lambda word: print("RESULT " + word)
    to = (secrets or {}).get("DIGEST_TO", "")
    data = open(args.file, "rb").read()
    if secrets is None or not ADDR.fullmatch(to) or sha(to) != args.to_sha or sha(data) != args.sha:
        return out("stop")
    os.environ.update(secrets)
    mail = notify.mailer()
    try:
        mode, host, port, wait, api = mail.settings(args.root)
        if mode == "off":
            return out("stop")
        keys = mail.secrets(mode, False)
    except mail.Stop:
        return out("stop")
    folder, flow = lb.loop_dir(args.root), notify.flow_path()
    got = mailbox.claim(folder, args.lkey, flow, args.root, free=True)
    own = str(mailbox.ledger(folder, args.root)[0].get("sent", {}).get(args.lkey))
    age = time.time() - int(own.rpartition("@")[2].rstrip("!") or 0) if own.rpartition("@")[2].rstrip("!").isdigit() else 0
    if got == "sent" and own.partition("@")[0] == mailbox.machines.me() and not own.endswith("!") and age > 60:  # not while another sender may be mid-send
        got = True  # our own claim that never reached a send (refused and not released): reclaim it
    if got == "sent" and own.partition("@")[0] == mailbox.machines.me() and not own.endswith("!"):
        got = "budget"  # our own claim that never reached a send, still young: the slot goes back and the next tick retries
    if got != True:  # noqa: E712 - True, "sent" or "budget"
        return out("sent" if got == "sent" else "budget")
    def free(word):
        try:
            ok = mailbox.claim(folder, args.lkey, flow, args.root, release=True) is True
        except Exception:
            ok = False
        out(word if ok else "stuck")
    if args.ans in mailbox.ledger(folder, args.root)[0].get("sent", {}):
        try:
            mailbox.claim(folder, args.lkey, flow, args.root, release=True)
        except Exception:  # noqa: BLE001 - answered ends the item even if the release fails
            pass
        return out("answered")
    page = json.loads(data)
    try:
        outcome, _, _ = mail.deliver(mode, keys, page["subject"], page["text"], page["html"], (host, port, wait, api))
    except Exception:
        outcome = "unknown"
    if outcome == "refused":
        return free("refused")
    for _ in range(3):
        try:
            if mailbox.claim(folder, args.lkey, flow, args.root, mark=True) is True:
                break
        except Exception:  # noqa: BLE001 - the mark is a courtesy to a later reclaim
            pass
    return out("ok" if outcome == "ok" else "unknown")


class Cut(BaseException):
    """The cap fired: not an Exception, so no `except OSError` or `except Exception` inside a step can swallow it."""


def cut(seconds, what):
    """Cut the process after `seconds` (SIGALRM) so no step can run past its interval."""
    def handler(*_):
        raise Cut(what)
    signal.signal(signal.SIGALRM, handler)
    signal.alarm(max(1, int(seconds)))


def rest(root, test=None):
    """The slow work, run apart: watcher jobs, the board page, then the full check-in for the lines the fast source cannot see."""
    folder, jobs = lb.loop_dir(root), mailbox.jobs_dir(root)
    try:
        cut(FULL + 150, "the slow pass")
        for name in sorted(os.listdir(jobs)) if os.path.isdir(jobs) else []:
            name.endswith(".json") and mailbox.resume(root, os.path.join(jobs, name))
        subprocess.run([sys.executable, os.path.join(HERE, "board_page.py"), "checkin"], cwd=root, timeout=60)
        run(root, subprocess.run([sys.executable, os.path.join(HERE, "checkin.py")], cwd=root, capture_output=True, text=True, timeout=FULL).stdout, test=test)
    except (subprocess.TimeoutExpired, Cut):
        notify.say("the slow pass timed out; the housekeeping lines wait for the next one")
    finally:
        signal.alarm(0)
        try:
            pidf = os.path.join(folder, "tick-rest.pid")
            open(pidf).read() == str(os.getpid()) and os.remove(pidf)
        except OSError:
            pass
    return 0


def flush(root):
    """Answered markers that could not be written when the owner replied: write them now."""
    folder = lb.loop_dir(root)
    path = os.path.join(folder, "notified.json")
    for item in notify.read_json(path).get("ans_queue", []):
        if not (isinstance(item, list) and len(item) == 2):
            continue
        if mailbox.claim(folder, "ans:%s@%d" % (item[0], item[1]), notify.flow_path(), root, free=True) in (True, "sent"):
            update(path, lambda s, i=item: s.__setitem__("ans_queue", [x for x in s.get("ans_queue", []) if x != i]))


def tick(root, test=None, now=None, rest=True):
    """What the mailbox tick runs (every 40 s): the slow work apart (one at a time, at most every 5 minutes), the fast pass here."""
    import page_fast
    folder = lb.loop_dir(root)
    sweep(folder)
    pidf = os.path.join(folder, "tick-rest.pid")
    try:
        if time.time() - os.path.getmtime(pidf) > 600:  # a pid file that old is a hung or recycled one
            raise ValueError
        os.kill(int(open(pidf).read()), 0)
    except (OSError, ValueError):  # no live earlier one
        try:
            if rest and (not os.path.exists(pidf + ".at") or time.time() - os.path.getmtime(pidf + ".at") >= 300):  # rest is False only for the toy-only --no-rest
                proc = subprocess.Popen([sys.executable, os.path.abspath(__file__), "rest", "--root", root] + (["--test-mail-env", test] if test else []), cwd=root,
                                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                for name in (pidf, pidf + ".at"):
                    with open(name, "w") as handle:
                        handle.write(str(proc.pid))
        except OSError:  # the slow pass could not start this tick: the page pass still runs
            notify.say("the slow pass could not start")
    try:
        cut(float(os.environ.get("LOOP_TICK_CAP") or SOURCE + START + KILL + 3 * LOCK), "the tick")
        flush(root)
        return run(root, page_fast.text(root, now), now=now, test=test, full=False)
    except (Exception, Cut) as err:  # noqa: BLE001 - a page pass that fails or is cut never stops the tick
        notify.say("the page pass stopped: %s" % type(err).__name__)
        return 0
    finally:
        signal.alarm(0)


def status(args):
    import plistlib
    try:
        with open(mailbox.plist_path(), "rb") as handle:
            every = plistlib.load(handle).get("StartInterval")
    except (OSError, ValueError):
        every = None
    held = sum(1 for e in notify.read_json(os.path.join(lb.loop_dir(args.root), "notified.json")).get("page", {}).values() if e.get("state") == "held")
    print("PAGE: tick every %s s%s; %d page(s) held" % (every, "" if every and every <= 120 else " (reinstall: mailbox.py install)", held))
    return 0


def main():
    top = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    top.add_argument("cmd", choices=["send", "tick", "status", "one", "rest"])
    top.add_argument("--root", default=".")
    top.add_argument("--now", type=float)
    top.add_argument("--text-stdin", action="store_true")
    top.add_argument("--test-mail-env")
    top.add_argument("--no-rest", action="store_true")
    for flag in ("--file", "--sha", "--to-sha", "--lkey", "--ans"):
        top.add_argument(flag)
    args = top.parse_args()
    args.root = os.path.abspath(args.root)
    if args.cmd == "one":
        return one(args)
    if args.cmd == "status":
        return status(args)
    if args.cmd == "rest":
        return rest(args.root, args.test_mail_env)
    if args.cmd == "tick":
        return tick(args.root, args.test_mail_env, args.now, not args.no_rest)
    sweep(lb.loop_dir(args.root))
    return run(args.root, sys.stdin.read() if args.text_stdin else "", args.now, args.test_mail_env)


if __name__ == "__main__":
    sys.exit(main())
