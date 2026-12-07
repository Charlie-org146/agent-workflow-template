#!/usr/bin/env python3
"""task_end.py check|close TASK [--root DIR]: the task-end round, the fixed checks when a task ends (TASK-4, #6073).

`check` reads the task file `.loop/tasks/TASK.md` (its `Goals:` line) and prints one line per check, each naming its source and the UTC
clock time it was read:
    OK <id> [source: <file or call>; at <time>]
    NOT PRESENT <id>: <why> [source: ...; at ...]   (counts as OK: a tool that is not on main yet, or a goal with no worktree)
    MISSING <id>: <what> [source: ...; at ...]
It exits 0 when no line is MISSING and 3 otherwise. The fixed set is the data file task_end_checks.tsv (id, tool, result, text); the set
of readers is below. `close` runs `check`; on any MISSING it prints them and changes nothing; on all OK it writes the decision list to
`<git-common-dir>/loop/runs/TASK.end.md` and a mark `TASK.closed` beside it (nothing under .loop/tasks), and a second close is a no-op.
Every gh and git call has a timeout (60 seconds; TASK_END_TIMEOUT sets it for the toy) and a timeout prints `MISSING <id>: timeout`.
gh is read only (TASK_END_GH names the command, for the toy). No model call. Standard library only."""
import datetime
import glob
import json
import os
import re
import subprocess
import sys

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
HERE = os.path.dirname(os.path.abspath(__file__))


class Timeout(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def limit():
    return int(os.environ.get("TASK_END_TIMEOUT") or 60)


def run(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=limit())
    except subprocess.TimeoutExpired:
        raise Timeout()
    except OSError as e:
        raise RuntimeError(str(e))
    return r


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().replace("\r", "")
    except OSError:
        return None


def root_of(args):
    for i, a in enumerate(args):
        if a == "--root" and i + 1 < len(args):
            return os.path.abspath(args[i + 1])
    r = run(["git", "rev-parse", "--show-toplevel"])
    return r.stdout.strip() or os.getcwd()


def runs_dir(root):
    r = run(["git", "rev-parse", "--git-common-dir"], cwd=root)
    common = r.stdout.strip()
    common = common if os.path.isabs(common) else os.path.join(root, common)
    return os.path.join(common, "loop", "runs")


def checks():
    path = os.environ.get("TASK_END_CHECKS") or os.path.join(HERE, "task_end_checks.tsv")
    rows = []
    for line in (read(path) or "").split("\n"):
        if line and not line.startswith("#"):
            p = (line.split("\t") + ["", "", "", ""])[:4]
            rows.append(dict(id=p[0], tool=p[1], result=p[2], text=p[3]))
    return rows


def goals_of(root, task):
    text = read(os.path.join(root, ".loop", "tasks", task + ".md"))
    if text is None:
        return None
    m = re.search(r"^- Goals:[ \t]*(.*)$", text, re.M)
    return [g.strip() for g in m.group(1).split(",") if g.strip()] if m else []


def run_state(runs, slug):
    text = read(os.path.join(runs, slug + ".json"))
    try:
        return json.loads(text) if text else None
    except ValueError:
        return None


def tag(source):
    return " [source: %s; at %s]" % (source, now())


def check_records(ctx, row):
    """Every goal has its design and plan record, and a run record."""
    bad = []
    for g in ctx["goals"]:
        st = ctx["state"][g]
        base = os.path.join((st or {}).get("worktree") or ctx["root"], ".loop", "goals")
        if st is None:
            bad.append("%s has no run record" % g)
        for kind in ("design", "plan"):
            if not os.path.isfile(os.path.join(base, "%s.%s.md" % (g, kind))) and not os.path.isfile(os.path.join(ctx["root"], ".loop", "goals", "%s.%s.md" % (g, kind))):
                bad.append("%s has no %s record" % (g, kind))
    src = ".loop/goals/*.design.md, *.plan.md, runs/*.json"
    return ("MISSING", "; ".join(bad), src) if bad else ("OK", "", src)


def done_numbers(root, st, slug):
    """The numbers of the goal's done lines that need a row: every numbered line but the standard package line."""
    for base in ((st or {}).get("worktree") or "", root):
        text = read(os.path.join(base, ".loop", "goals", slug + ".md")) if base else None
        if text is not None:
            block = text.split("## Done lines")[-1].split("\n## ")[0]
            return [int(m.group(1)) for m in re.finditer(r"^(\d+)\. (?!The standard package line)", block, re.M)]
    return []


def check_done_lines(ctx, row):
    """Every goal has a regression row and its pull request's checks passed at the head (REG-4: not only that a row exists)."""
    rows = read(os.path.join(ctx["root"], ".loop", "regression.tsv")) or ""
    named = set()
    for line in rows.split("\n"):
        p = line.split("\t")
        if len(p) > 3 and not line.startswith("#"):
            named.add(p[3])
    gh = os.environ.get("TASK_END_GH") or "gh"
    bad = []
    for g in ctx["goals"]:
        st = ctx["state"][g] or {}
        need = done_numbers(ctx["root"], st, g)
        if g not in named and any("%s:%d" % (g, n) not in named for n in need) or (g not in named and not need):
            bad.append("%s has no regression row for every done line" % g)
        pr = str(st.get("pr") or "")
        if not pr:
            bad.append("%s has no pull request" % g)
            continue
        r = run([gh, "pr", "view", pr.split("/")[-1], "--json", "headRefOid,statusCheckRollup"], cwd=ctx["root"])
        try:
            info = json.loads(r.stdout)
        except ValueError:
            bad.append("%s: pull request %s unreadable" % (g, pr))
            continue
        marks = [c.get("conclusion") or c.get("state") or "" for c in info.get("statusCheckRollup") or []]
        if not marks or any(m.upper() not in ("SUCCESS", "SKIPPED", "NEUTRAL") for m in marks):
            bad.append("%s: its checks have not passed at head %s" % (g, (info.get("headRefOid") or "?")[:8]))
    src = ".loop/regression.tsv and gh pr view"
    return ("MISSING", "; ".join(bad), src) if bad else ("OK", "", src)


def check_uncommitted(ctx, row):
    """No uncommitted file in a goal's worktree; an absent worktree is NOT PRESENT, never a bare OK."""
    bad, absent = [], []
    for g in ctx["goals"]:
        wt = (ctx["state"][g] or {}).get("worktree") or ""
        if not wt or not os.path.isdir(wt):
            absent.append(g)
            continue
        r = run(["git", "status", "--porcelain"], cwd=wt)
        if r.returncode != 0:
            bad.append("%s: git status failed in its worktree" % g)
        elif r.stdout.strip():
            bad.append("%s has uncommitted files" % g)
    src = "git status --porcelain"
    if bad:
        return "MISSING", "; ".join(bad), src
    if absent:
        return "NOT PRESENT", "; ".join("%s has no worktree" % g for g in absent), src
    return "OK", "", src


def check_unreported(ctx, row):
    """No run record with an open finding or an owner wait."""
    bad = []
    for g in ctx["goals"]:
        st = ctx["state"][g] or {}
        if st.get("finding"):
            bad.append("%s has an unreported finding" % g)
        if st.get("waiting"):
            bad.append("%s is waiting on the owner" % g)
    src = "runs/*.json (finding, waiting)"
    return ("MISSING", "; ".join(bad), src) if bad else ("OK", "", src)


def check_result(ctx, row):
    """A build-rule tool's result: NOT PRESENT while the tool is not on main; MISSING when it is on main and its result is absent or failing."""
    if not os.path.isfile(os.path.join(ctx["root"], row["tool"])):
        return "NOT PRESENT", "%s is not on main" % row["tool"], row["tool"]
    text = read(os.path.join(ctx["root"], row["result"]))
    if text is None:
        return "MISSING", "no result at %s" % row["result"], row["result"]
    if not text.strip().upper().startswith("PASS"):
        return "MISSING", "the result at %s does not say PASS" % row["result"], row["result"]
    return "OK", "", row["result"]


READERS = {"records": check_records, "done-lines": check_done_lines, "uncommitted": check_uncommitted, "unreported": check_unreported}


def evaluate(root, task):
    """The printed lines and whether any is MISSING."""
    out, goals = [], goals_of(root, task)
    if not goals:
        why = "no task file .loop/tasks/%s.md" % task if goals is None else "the task lists no goals"
        return ["MISSING task: %s%s" % (why, tag(".loop/tasks/%s.md" % task))], True
    runs = runs_dir(root)
    ctx = {"root": root, "goals": goals, "state": {g: run_state(runs, g) for g in goals}}
    missing = False
    rows = checks()
    if not rows:
        return ["MISSING checks: the check set is empty or unreadable%s" % tag("task_end_checks.tsv")], True
    for row in rows:
        reader = READERS.get(row["id"]) if not row["tool"] or row["tool"] == "-" else check_result
        try:
            if reader is None:
                verdict, why, src = "MISSING", "no reader for this check", "task_end_checks.tsv"
            else:
                verdict, why, src = reader(ctx, row)
        except Timeout:
            verdict, why, src = "MISSING", "timeout", "git or gh call (%ds limit)" % limit()
        except Exception as e:  # a reader that cannot read is MISSING, never a traceback
            verdict, why, src = "MISSING", "unreadable (%s)" % type(e).__name__, "git or gh call"
        missing = missing or verdict == "MISSING"
        out.append("%s %s%s%s" % (verdict, row["id"], (": " + why) if why else "", tag(src)))
    return out, missing


def close(root, task, lines):
    runs = runs_dir(root)
    mark, listing = os.path.join(runs, task + ".closed"), os.path.join(runs, task + ".end.md")
    if os.path.exists(mark):
        print("already closed: %s" % task)
        return 0
    os.makedirs(runs, exist_ok=True)
    body = ["# Task end: %s" % task, "", "Closed %s." % now(), ""]
    for g in goals_of(root, task):
        body.append("- %s: %s" % (g, "; ".join(x for x in ("run record present" if run_state(runs, g) else "no run record",) if x)))
    body += ["", "## Checks", ""] + ["- " + x for x in lines]
    with open(listing, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(body) + "\n")
    with open(mark, "w", encoding="utf-8", newline="\n") as f:
        f.write("closed %s\n" % now())
    print("closed: %s (decision list %s)" % (task, listing))
    return 0


def main(argv):
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if len(argv) < 2 or argv[0] not in ("check", "close"):
        print(__doc__.split("\n")[0])
        return 2
    cmd, task = argv[0], argv[1]
    try:
        root = root_of(argv)
        if cmd == "close" and os.path.exists(os.path.join(runs_dir(root), task + ".closed")):
            print("already closed: %s" % task)
            return 0
        lines, missing = evaluate(root, task)
        print("\n".join(lines))
        if missing:
            if cmd == "close":
                print("REFUSED: %s stays open; nothing was changed." % task)
            return 3
        return close(root, task, lines) if cmd == "close" else 0
    except Timeout:
        print("MISSING task: timeout")
        return 3
    except Exception as e:
        print("MISSING task: unreadable (%s)" % type(e).__name__)
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
