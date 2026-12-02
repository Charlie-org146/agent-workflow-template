#!/usr/bin/env python3
"""The console's rule check (CNSL-5, CNSL-6, CNSL-9, CNSL-10): one line each for S1, S2, P1, P2, P3 and T2, from this repo's own
records and GitHub. Read-only, no model call, nothing written. A source that can't be read prints `?`, never a tick.
Settings: the `console` dict in .loop/config.json (file, ready_wait, late_factor, merge_within, gate_stale), merged per key over
DEFAULTS. `file` is the repo-relative lists file (s1_paused, task_goals, timer_log, records, rules); empty = no console, and the
package defaults in ../console/console.json are read."""
import datetime
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import board_status as bs  # noqa: E402
import graph  # noqa: E402

DEFAULTS = {"file": "", "ready_wait": 10, "late_factor": 2, "merge_within": 15, "gate_stale": 30}
IDS = ("S1", "S2", "P1", "P2", "P3", "T2")
OK, NO, UNK = "\u2713", "\u2717", "?"
PACKAGE = os.path.join(HERE, "..", "console")
SECTIONS = ("all sessions", "dependencies", "needs you", "coming up", "re plan", "auto answered", "archived")


def run(args, root, wait=20):
    try:
        done = subprocess.run(args, cwd=root, capture_output=True, text=True, timeout=wait)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def top(root):
    return (run(["git", "rev-parse", "--show-toplevel"], root) or root).strip()


def read(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def config(root):
    cfg = read(os.path.join(root, ".loop", "config.json"))
    return cfg if isinstance(cfg, dict) else {}


def settings(cfg):
    given = cfg.get("console")
    out = dict(DEFAULTS, **{k: v for k, v in given.items() if k in DEFAULTS} if isinstance(given, dict) else {})
    for key, value in DEFAULTS.items():
        if key != "file" and not isinstance(out[key], (int, float)) or isinstance(out[key], bool):
            out[key] = value
    return out


def lists_file(root, cfg):
    """(repo-relative path or "", refusal text): a path that is absolute or leaves the repo is refused, not read."""
    name = str(settings(cfg)["file"] or "")
    if not name:
        return "", ""
    try:
        full = os.path.realpath(os.path.join(root, name))
    except ValueError:  # a NUL byte or the like: not a path at all
        return "", "console file %r refused: it is not a usable path" % name
    inside = full.startswith(os.path.realpath(root) + os.sep)
    if os.path.isabs(name) or ".." in name.replace("\\", "/").split("/") or not inside:
        return "", "console file %s refused: it must be a path inside this repo" % name
    return name, ""


def active(root, cfg):
    """True when the repo is set to run a console: console.file is not empty, a refused or unreadable value included, so a bad
    value is reported by the check-in, the hook and health and never turns them off."""
    return bool(str(settings(cfg)["file"] or ""))


def broken(root, cfg):
    """Why a set console.file cannot be used: refused (outside the repo, absolute, ..) or unreadable; "" when it is fine or off."""
    name, refusal = lists_file(root, cfg)
    if refusal:
        return refusal
    if name and not isinstance(read(os.path.join(root, name)), dict):
        return "console file %s cannot be read" % name
    return ""


def lists(root, cfg):
    name, _ = lists_file(root, cfg)
    found = read(os.path.join(root, name) if name else os.path.join(PACKAGE, "console.json"))
    return found if isinstance(found, dict) else {}


def stamp(text):
    return graph.parse_at(text)


def records(root):
    """slug -> run record (None when unreadable), from <git common dir>/loop/runs."""
    common = (run(["git", "rev-parse", "--git-common-dir"], root) or ".git").strip()
    folder = os.path.join(os.path.abspath(os.path.join(root, common)), "loop", "runs")
    found = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith(".json"):
            rec = read(os.path.join(folder, name))
            found[name[:-5]] = rec if isinstance(rec, dict) else None
    return found


def last_activity(root, slug, rec):
    """The newest of the goal's log stamps, its updated stamp and its branch's last commit."""
    marks = [stamp(str(line).split(" ", 1)[0]) for line in rec.get("log") or []] + [stamp(rec.get("updated"))]
    commit = (run(["git", "log", "-1", "--format=%cI", "refs/heads/loop/" + slug], root) or "").strip()
    marks.append(stamp(commit))
    marks = [m.astimezone(datetime.timezone.utc) if m.tzinfo else m.replace(tzinfo=datetime.timezone.utc) for m in marks if m]
    return max(marks) if marks else None


def mins(moment, now):
    return int((now - moment).total_seconds() // 60)


def s1(root, data):
    paused = data.get("s1_paused") or {}
    moved = []
    for branch, sha in paused.items():
        head = (run(["git", "rev-parse", "refs/heads/" + branch], root) or "").strip()
        if not (sha and head.startswith(str(sha))):
            moved.append("%s moved (%s, now %s)" % (branch, sha, head or "gone"))
    return "S1 %s %d paused goal%s%s" % (NO if moved else OK, len(paused), "" if len(paused) == 1 else "s", ": " + "; ".join(moved) if moved else " unmoved")


def goals(recs, data):
    named = data.get("task_goals") or []
    return {slug: recs.get(slug) for slug in named} if named else {s: r for s, r in recs.items() if r and r.get("status") != "done"}


def s2_p1_p2(root, cfg, data, num, now):
    recs = records(root)
    wanted = goals(recs, data)
    bad = [s for s, r in wanted.items() if r is None]
    live = {s: r for s, r in wanted.items() if r}
    waiting, silent, late, blind = [], [], [], {"P1": [], "P2": []}
    quiet = graph.silent_limit(cfg) // 60
    seconds = lambda r: bs.seconds_by_step(r, now)
    done = [r for r in recs.values() if r]
    for slug, rec in live.items():
        seen = last_activity(root, slug, rec)
        idle = mins(seen, now) if seen else None
        if rec.get("status") in ("queued", "failed", "stopped") and (idle is None or idle > num["ready_wait"]):
            waiting.append("%s: %s at %s for %s" % (slug, rec.get("status"), rec.get("step"), "%d min" % idle if idle is not None else "an unknown time"))
        if rec.get("status") in ("running", "waiting"):
            if idle is None:
                blind["P1"].append("%s has no commit, step or report stamp" % slug)
            if idle is not None and idle > quiet:
                silent.append("%s: nothing for %d min (step %s)" % (slug, idle, rec.get("step")))
        if rec.get("status") == "running":
            step = rec.get("step")
            usual = bs.usual(done, rec, step, seconds)
            spent = seconds(rec).get(step)
            if not usual:
                blind["P2"].append("%s: no finished goal to compare step %s with" % (slug, step))
            if usual and spent and spent > usual * num["late_factor"]:
                late.append("%s %s: %d min against a usual %d" % (slug, step, spent // 60, usual // 60))
    out = []
    for name, found, ok in (("S2", waiting, "no ready goal waits past %d min" % num["ready_wait"]),
                            ("P1", silent, "no goal silent past %d min" % quiet),
                            ("P2", late, "no step past %s times its usual time" % num["late_factor"])):
        if found:
            out.append("%s %s %s" % (name, NO, "; ".join(found)))
        elif bad:
            out.append("%s %s run record %s unreadable" % (name, UNK, ", ".join(bad)))
        elif blind.get(name):
            out.append("%s %s %s" % (name, UNK, "; ".join(blind[name])))
        else:
            out.append("%s %s %s" % (name, OK, ok))
    return out


def p3(root, data, num, now):
    named = ["loop/" + s for s in data.get("task_goals") or []]
    text = run(["gh", "pr", "list", "--state", "open", "--limit", "30", "--json", "number,headRefName,headRefOid"], root, 10)
    try:
        pulls = json.loads(text) if text is not None else None
    except ValueError:
        pulls = None
    if pulls is None:
        return "P3 %s GitHub could not be read" % UNK
    late, began = [], datetime.datetime.now()
    for pull in pulls:
        if (datetime.datetime.now() - began).total_seconds() > 25:
            return "P3 %s GitHub answered too slowly" % UNK
        if named and pull.get("headRefName") not in named:
            continue
        got = run(["gh", "run", "list", "--branch", str(pull.get("headRefName")), "--limit", "1", "--json", "conclusion,status,updatedAt,headSha"], root, 10)
        try:
            latest = (json.loads(got) or [None])[0] if got is not None else None
        except ValueError:
            return "P3 %s a run list could not be read" % UNK
        when = stamp(latest.get("updatedAt")) if latest else None
        if latest and when and latest.get("conclusion") == "success" and latest.get("headSha") == pull.get("headRefOid") and mins(when, now) > num["merge_within"]:
            late.append("#%s green for %d min and not merged" % (pull.get("number"), mins(when, now)))
    return "P3 %s %s" % (NO, "; ".join(late)) if late else "P3 %s no green pull request waits past %d min" % (OK, num["merge_within"])


def within(root, rel):
    """The absolute path of a repo-relative name from the lists file, or "" when it is absolute or leaves the repo."""
    full = os.path.realpath(os.path.join(root, str(rel or "")))
    return full if rel and not os.path.isabs(str(rel)) and full.startswith(os.path.realpath(root) + os.sep) else ""


def timer_log(root, data):
    path = within(root, data.get("timer_log"))
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().splitlines()
    except OSError:
        return None


def t2(root, data):
    lines = timer_log(root, data)
    if lines is None:
        return "T2 %s the timer log could not be read" % UNK
    cutoff = (datetime.datetime.now() - datetime.timedelta(minutes=60)).strftime("%Y-%m-%d %H:%M")
    checks = [l for l in lines if l[:16] >= cutoff and " gate check:" in l]
    noisy = [l for l in checks if not l.rstrip().endswith("gate check: clean")]
    if not checks:
        return "T2 %s no gate check ran in the last hour" % UNK
    return "T2 %s %d of %d gate checks in the last hour were not one clean line (0 allowed)" % (NO if noisy else OK, len(noisy), len(checks))


CACHE = {}


def lines(root=None):
    """The six rule lines, in order. One answer per root for 30 seconds (a check-in and the snapshot share it); a failure
    inside gives six ? lines, never an exception. A cross or ? line also names the number it was measured against."""
    root = top(root or os.getcwd())
    kept = CACHE.get(root)
    if kept and (datetime.datetime.now() - kept[0]).total_seconds() < 30:
        return list(kept[1])
    cfg = config(root)
    num = settings(cfg)
    if active(root, cfg) and broken(root, cfg):  # a bad console.file is loud: six crosses naming it
        found = ["%s %s %s" % (rule, NO, broken(root, cfg)) for rule in IDS]
        CACHE[root] = (datetime.datetime.now(), found)
        return list(found)
    try:
        data, now = lists(root, cfg), datetime.datetime.now(datetime.timezone.utc)
        a, b, c = s2_p1_p2(root, cfg, data, num, now)
        found = [s1(root, data), a, b, c, p3(root, data, num, now), t2(root, data)]
    except Exception as error:
        found = ["%s %s the rule check could not run (%s)" % (rule, UNK, type(error).__name__) for rule in IDS]
    limits = {"S2": num["ready_wait"], "P1": graph.silent_limit(cfg) // 60, "P2": num["late_factor"], "P3": num["merge_within"], "T2": 0}
    found = [l if l.split(" ")[1] == OK or "(limit" in l or l[:2] not in limits else "%s (limit %s)" % (l, limits[l[:2]]) for l in found]
    CACHE[root] = (datetime.datetime.now(), found)
    return list(found)


def hook_problems(text, cwd):
    """Done line 4: with a console set, the check-in's Rules section must carry all six rules, each with a tick, a cross or ?."""
    root = top(cwd or os.getcwd())
    cfg = config(root)
    if not active(root, cfg):
        return []
    body, inside, fenced = None, False, False
    for line in str(text or "").splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            fenced = not fenced
            continue
        if fenced:
            continue
        name = re.sub(r"[\s>#*_`:-]+", " ", line).strip().lower()
        if re.match(r"^\s{0,3}(#+\s*)?[*_`]*Rules[*_`]*:?\s*$", line):
            body, inside = [], True
        elif inside and (name in SECTIONS or re.match(r"^\s{0,3}#+\s", line)):
            inside = False
        elif inside:
            body.append(line)
    bad = [broken(root, cfg)] if broken(root, cfg) else []
    if body is None:
        return bad + ["missing section Rules (the rules block: %s)" % " ".join(IDS)]
    return bad + ["missing rule %s in Rules" % rule for rule in IDS
                  if not any(re.match(r"^[\s>*_`-]*%s\s+[\u2713\u2717?]" % rule, line) for line in body)]
