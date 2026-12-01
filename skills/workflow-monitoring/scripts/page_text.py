"""The words of a page (page.py): the page text, the question and background split, and the leak check on what goes out."""
import os
import re
import signal
import stat
import subprocess
import sys
import textwrap
import time
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mail_template  # noqa: E402
import mailbox  # noqa: E402

MOST = 3
EVERY, HELD = 7200, 1800
GONE = 86400
HOME = re.compile(r"/(?:Users|home)/\S+|[A-Za-z]:\\(?:Users)\\\S+|flow\.json")
TOKEN = re.compile(r"\b(?:ghp_|github_pat_|sk-|xox[a-z]-|AKIA)\w+|Bearer\s+\S+|\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[a-z])(?=[A-Za-z0-9]*[A-Z])[A-Za-z0-9]{32,}\b")
HEX = re.compile(r"\b[0-9a-fA-F]{32,}\b")


def leak(text, values=(), root="."):
    low = text.lower()
    for hexrun in HEX.findall(text):
        known = len(hexrun) == 40 and hexrun == hexrun.lower() and subprocess.run(
            ["git", "cat-file", "-e", hexrun + "^{commit}"], cwd=root, capture_output=True).returncode == 0
        if not known:
            return "a hex string"
    hit = HOME.search(text) or TOKEN.search(text) or next((v for v in values if len(v) >= 4 and v.lower() in low), None)
    return "a path, token or secret value" if hit else ""


def wrap(label, text, lines=None, width=60):
    rows = textwrap.wrap(("%s %s" % (label, text)).strip(), width, subsequent_indent="  ") or [label]
    return rows if lines is None or len(rows) <= lines else rows[:lines - 1] + [rows[lines - 1][:width - 4] + " ..."]


def parts(action):
    head = re.split(r"\s*(?:;\s*)?(?:options?|recommended):", re.sub(r"\s*\[[^\[\]]*\]\s*$", "", action), maxsplit=1, flags=re.I)[0]
    first, _, rest = head.partition(". ")
    return first.strip() or action[:120], rest.strip()


def goal_note(root, slug):
    try:
        with open(os.path.join(root, ".loop", "goals", slug + ".md"), encoding="utf-8") as handle:
            rows = [x.strip() for x in handle.read().split("\n")]
    except OSError:
        return "", ""
    body = [x for x in rows if x and not x.startswith(("#", "-", "<!--"))]
    return next((x.lstrip("# ") for x in rows if x.startswith("#")), ""), body[0] if body else ""


def build(root, slug, action, qa, repo, count, bare=False):
    if bare:
        return "Page: an item needs you", "An item waits on you. Answer it in the operation session; its check-in lists it.\n"
    words, rec = mailbox.options("needs you", action) if re.search(r"options?:", action, re.I) else ([], 0)
    question, extra = parts(action)
    title, note = goal_note(root, slug)
    risky = bool(mailbox.RISKY.search(action))
    safe = lambda s: re.sub(r"[\"'`$]", "", s)
    opts = [x for i, w in enumerate(words, 1) for x in wrap("%d." % i, w[:100] + (" (recommended)" if i - 1 == rec else ""))] or ["none, this one is an action for you"]
    if not words:
        typed = wrap("", "Do this in the operation session, then reply done or later in your own words.")
    else:
        reply = "Reply to this mail with your own words (a number is refused here): <what you want>" if risky else "Reply to this mail with: %d. The operation session records it." % (rec + 1)
        typed = wrap("", reply) + wrap("", "Or tell the operation session: %s: %s" % (slug, safe(words[rec])[:60]))
    back = wrap("", " ".join(t for t in (extra, note) if t), 5)
    head = "Reminder %d of %d: this item still waits." % (count + 1, MOST) + (" Last reminder." if count + 1 == MOST else "") if count else ""
    fit = lambda slot, text: mail_template.fit("page", slot, text, wrap)
    try:
        slots = dict(reminder=head, slug=slug, task=fit("task", title or question), question=fit("question", question), options="\n".join(opts),
                     type="\n".join(typed), background=("\n" + "\n".join(back)) if extra or note else " none", repo=repo, qid=qa)
        text = mail_template.render("page", slots)
    except mail_template.Refused:  # safety net (named in the PR notes): a missing or broken page.txt sends today's page text unchanged
        text = "\n".join(([head] if head else []) + ["Goal: %s" % slug] + wrap("Task:", title or question) + wrap("Question:", question) + ["Options:"] + opts + ["Type:"] + typed
                         + (["Background:"] + back if extra or note else ["Background: none"]) + ["", "Repo: %s. Question id: %s" % (repo, qa)]) + "\n"
    return ("Reminder %d of %d: " % (count + 1, MOST) if count else "") + "Page: %s needs you [%s]" % (slug, qa), text


def pending_change(folder, change):
    """mailbox.json under its own lock; an unreadable file is kept aside, never wiped. False when the lock was not got in time."""
    import notify_gate as gate
    path = os.path.join(folder, "mailbox.json")
    if not gate.lock(path, 3):
        return False
    try:
        data = mailbox.read_json(path)
        if not data and os.path.exists(path) and os.path.getsize(path) > 2:
            os.replace(path, path + ".bad")
        change(data)
        mailbox.write_json(path, data)
    finally:
        gate.unlock(path)
    return True


def day_of(ledger, hk, now):
    best = None
    for name, value in ledger.items():
        m = re.fullmatch(r"h%s@(\d+)#1" % hk, name)
        stamp = str(value).rstrip("!").rpartition("@")[2]
        if m and stamp.isdigit() and now - int(stamp) < GONE and (best is None or int(m.group(1)) > best):
            best = int(m.group(1))
    return best if best is not None else int(now // 86400)


class Cut(BaseException):
    """The cap fired: not an Exception, so no `except OSError` or `except Exception` inside a step can swallow it."""


def cut(seconds, what):
    """Cut the process after `seconds` (SIGALRM) so no step can run past its interval. Windows has no SIGALRM: there is no alarm there
    and the deadline relies on the existing time checks and kills."""
    if not hasattr(signal, "SIGALRM"):
        return

    def handler(*_):
        raise Cut(what)
    signal.signal(signal.SIGALRM, handler)
    signal.alarm(max(1, int(seconds)))


def uncut():
    """Disarm the alarm (nothing to disarm where there is no SIGALRM)."""
    hasattr(signal, "SIGALRM") and signal.alarm(0)


def stage_dir(folder):
    path = os.path.join(folder, "page-tmp")
    if not os.path.lexists(path):
        os.mkdir(path, 0o700)
        os.chmod(path, 0o700)
    if os.name == "nt":
        return path
    st = os.lstat(path)
    # Windows returned above: no uid there and the folder sits in the user's own profile, so the uid check is skipped, not weakened on POSIX
    return path if stat.S_ISDIR(st.st_mode) and st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode) == 0o700 else None  # posix-only branch


def sweep(folder):
    path = os.path.join(folder, "page-tmp")
    for name in os.listdir(path) if os.path.isdir(path) else []:
        try:
            os.path.getmtime(os.path.join(path, name)) < time.time() - 300 and os.remove(os.path.join(path, name))
        except OSError:
            pass


def status(args):
    import plistlib
    import live_board as lb
    import notify
    try:
        with open(mailbox.plist_path(), "rb") as handle:
            every = plistlib.load(handle).get("StartInterval")
    except (OSError, ValueError):
        every = None
    pages = notify.read_json(os.path.join(lb.loop_dir(args.root), "notified.json")).get("page")
    held = sum(1 for e in (pages.values() if isinstance(pages, dict) else []) if isinstance(e, dict) and e.get("state") == "held")
    print("PAGE: tick every %s s%s; %d page(s) held" % (every, "" if every and every <= 120 else " (reinstall: mailbox.py install)", held))
    return 0


def log_first(s, now, isq):
    s["page_log"] = [x for x in s.get("page_log", []) if isinstance(x, list) and now - x[0] < 3600] + [[now, int(isq)]]


def due(entry, now):
    if entry is None or "wait" in entry and not entry.get("count") and not entry.get("state"):  # never paged, or only held by the cap
        return "first"
    if entry.get("state") == "answered":
        return None
    if entry.get("state") == "held":
        return "held" if now - entry.get("last", 0) >= HELD else None
    return "again" if entry.get("count", 0) < MOST and now - entry.get("last", 0) >= EVERY and entry.get("state") != "mailing" else None
