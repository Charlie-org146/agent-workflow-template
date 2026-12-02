"""The plan view of the hourly email: the tasks of `.loop/plan.md` in plan order with their goals and status, what blocks what, the owner's asks of the day,
and the marks and unknowns of the goals. Reads only inside the repo (BR-NO-OUTSIDE-READ); every file's text is data, bounded and never run."""
import datetime
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import auto  # noqa: E402
import board_lines  # noqa: E402
import board_tasks  # noqa: E402
import graph  # noqa: E402
from page_text import wrap  # noqa: E402

CAP, LINES, FILE, DEPS, LINE = 40, 100, 65536, 12, 200
CTRL = re.compile(r"[\x00-\x1f\x7f-\x9f  ‪-‮⁦-⁩]")
TASK = re.compile(r"(\d+)\. (.+?) \| (.+?) \| (v[\d.]+)")
GOAL = re.compile(r"- goal ([\w-]+) \| (.+?) \| (.+)")
PAST = ("pr", "done")


def read(root, *parts):
    """Text of a file that really sits inside the repo (a symlink out of it is refused), cut at 64 KB; None when absent or refused."""
    path = os.path.join(root, *parts)
    try:
        if not os.path.realpath(path).startswith(os.path.realpath(root) + os.sep):
            return None
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read(FILE)
    except OSError:
        return None


def clean(line):
    return CTRL.sub(" ", line)[:LINE].strip()


def cap(rows, n=CAP):
    return rows[:n] + (["... %d more" % (len(rows) - n)] if len(rows) > n else [])


def parse_plan(text, unknown):
    items, order = [], []
    for raw in text.split("\n"):
        line = clean(raw)
        m, g = TASK.fullmatch(line), GOAL.fullmatch(line)
        if m:
            items.append(dict(n=int(m[1]), slug="task-" + m[1], name=m[2], what=m[3], rel=m[4]))
        elif g:
            items.append(dict(n=None, slug=g[1], name=g[1], what=g[2], rel="v1.1.0"))
        elif line.startswith("Order:"):
            order = re.findall(r"[\w-]+", line[6:])
        elif re.match(r"\d+\. |- goal ", line):
            unknown.append("a plan line was skipped (not in the plan's form): %s" % line[:50])
    return items[:300], order


def deps_of(root, n, unknown):
    """(depends on [plan numbers], priority or None) of brief task-N.md: `- Depends on:` wins over `- Needs:`."""
    text = read(root, ".loop", "tasks", "task-%d.md" % n) or ""
    pick = lambda key: re.search(r"^- +%s *: *(.*)$" % key, text, re.M | re.I)
    found = pick("depends on") or pick("needs")
    out = []
    for tok in re.findall(r"[\w.-]+", found.group(1) if found else "")[:DEPS]:
        m = re.fullmatch(r"(?:task-)?(\d+)", tok)
        if m:
            out.append(int(m[1]))
        else:
            unknown.append("task %d depends on %s, which names no plan task" % (n, tok[:30]))
    pr = pick("priority")
    return out, int(pr.group(1)) if pr and re.fullmatch(r"\d{1,3}", pr.group(1).strip()) else None


def view(root, runs, gone=()):
    """dict: tasks, later (lines), n_tasks, n_later, critical, tree (lines), unknown (list), task_of {goal slug: N}, plan (bool)."""
    unknown, text = [], read(root, ".loop", "plan.md")
    rows = {t["slug"]: t for t in board_tasks.tasks(root, runs, gone)}
    task_of = {s: int(t["slug"][5:]) for t in rows.values() if re.fullmatch(r"task-\d+", t["slug"]) for s, _, _ in t["goals"]}
    briefs = {t["slug"] for t in rows.values()}
    out = dict(items=[], tasks=[], later=[], n_tasks=0, n_later=0, critical=[], tree=[], unknown=unknown, task_of=task_of, plan=text is not None)
    if text is None:
        out["tasks"], out["critical"], out["tree"] = wrap("", "plan missing: .loop/plan.md is not in this repo, so no plan is read"), ["(plan missing)"], ["(plan missing)"]
        return out
    items, order = parse_plan(text, unknown)
    nums = {t["n"] for t in items if t["n"]}
    unknown += ["brief %s has no plan number" % s for s in sorted(briefs) if not re.fullmatch(r"task-\d+", s) or int(s[5:]) not in nums][:12]
    pos = {k: i for i, k in enumerate(order)}
    key = lambda p: (pos.get(str(p[1]["n"] or p[1]["slug"]), len(order)), p[0])
    items = [t for _, t in sorted(enumerate(items), key=key)]
    by_run = {r["slug"]: r for r in runs}
    for t in items:
        row = rows.get(t["slug"])
        t["deps"], t["prio"] = deps_of(root, t["n"], unknown) if t["n"] else ([], None)
        if t["n"]:
            planned = len(row["goals"]) if row else 0
            t["state"] = row["state"] if row and planned else "not started"
            t["done"], t["planned"] = (row["done"] if row else 0), planned
        else:
            t["state"] = (by_run[t["slug"]].get("status") or "running") if t["slug"] in by_run else "not started"
            t["done"], t["planned"] = 0, 0
        t["open"] = t["state"] not in ("done", "replaced")
    num = {t["n"]: t for t in items if t["n"]}
    unknown += ["task %d depends on %d, which is not in the plan" % (t["n"], d) for t in items if t["n"] for d in t["deps"] if d not in num][:12]
    cyc = board_lines.cycled([dict(slug=str(t["n"]), depends=[str(d) for d in t["deps"] if d in num]) for t in items if t["n"]])
    for t in items:
        t["by"] = [d for d in t["deps"] if d in num and num[d]["open"]]
        t["blocks"] = [u["n"] for u in items if u["n"] and t["n"] in u["deps"] and u["open"]] if t["n"] else []
        t["cycle"] = str(t["n"]) in cyc
    ranked = sorted([t for t in items if t["n"] and t["open"] and t["prio"]], key=lambda t: (t["prio"], items.index(t)))
    for i, t in enumerate(ranked, 1):
        t["rank"] = i
    tag = lambda n: "%d %s" % (n, num[n]["name"][:30])
    for t in items:
        who = ("%d. " % t["n"] if t["n"] else "goal ") + t["name"]
        head = wrap("-", "%s%s: %d of %d goals done, %s%s" % ("🔥 " if t.get("prio") == 1 and t["open"] else "", who, t["done"], t["planned"], t["state"], " (cycle)" if t["cycle"] else ""), 2)
        more = ("rank %d" % t["rank"] if t.get("rank") else "", "blocked by " + ", ".join(map(tag, t["by"])) if t["by"] else "", "blocks " + ", ".join(map(tag, t["blocks"][:6])) if t["blocks"] else "")
        head += ["  " + r for r in wrap("is:", t["what"], 2, 58) + (wrap("", "; ".join(x for x in more if x), 2, 58) if any(more) else [])]
        out["later" if t["rel"] == "v1.2.0" else "tasks"] += head
        out["n_later" if t["rel"] == "v1.2.0" else "n_tasks"] += 1
    out["tasks"], out["later"] = cap(out["tasks"], LINES) or ["(none)"], cap(out["later"], LINES) or ["(none)"]
    out["critical"], out["tree"] = chain(num, cyc), tree(num)
    out["items"] = items
    return out


def chain(num, cyc):
    memo = {}

    def deep(n):
        if n not in memo:
            memo[n] = ()
            ways = [deep(d) for d in num[n]["by"] if d in num and str(d) not in cyc]
            memo[n] = max(ways, key=len, default=()) + (n,)
        return memo[n]
    paths = [deep(n) for n in num if num[n]["open"] and str(n) not in cyc]
    path = max(paths, key=len, default=())
    lines = wrap("", "%d tasks: %s" % (len(path), " -> ".join("%d %s" % (n, num[n]["name"][:30]) for n in path)), 4) if len(path) > 1 else ["none: no unfinished task waits on another"]
    return lines + (wrap("", "A cycle in Depends on, left out: %s" % ", ".join(sorted(cyc)), 2) if cyc else [])


def tree(num):
    out = []
    for t in [t for t in num.values() if t["open"] and t["blocks"] and not t["by"]]:
        out += wrap("-", "%d %s" % (t["n"], t["name"][:40]), 1)
        for b in t["blocks"][:6]:
            out += ["  " + x for x in wrap("blocks", "%d %s" % (b, num[b]["name"][:40]), 1, 58)]
            out += ["    " + x for c in num[b]["blocks"][:6] for x in wrap("blocks", "%d %s" % (c, num[c]["name"][:40]), 1, 56)]
    return cap(out) or ["(none: no unfinished task waits on another)"]


def behind(items):
    """{task number: (tasks behind it, goals still to finish behind it)}: the whole chain of tasks that wait on it, through Depends on."""
    num = {i["n"]: i for i in items if i["n"]}

    def walk(n, seen):
        out = set()
        for b in num[n]["blocks"]:
            if b not in seen and b in num:
                out |= {b} | walk(b, seen | {b})
        return out
    chain = {n: walk(n, {n}) for n in num}
    return {n: (c, sum(max(num[b]["planned"] - num[b]["done"], 0) for b in c)) for n, c in chain.items()}


def goal_task(root, slug, run, task_of):
    """(task number or None, conflict text): the run state's record first, the goal file as the fallback; the brief's list only for the conflict check."""
    got = str((run or {}).get("task") or "")
    if not got.isdigit():
        found = re.search(r"^- Task: *(\d+) *$", read(root, ".loop", "goals", slug + ".md") or "", re.M)
        got = found.group(1) if found else ""
    brief = task_of.get(slug)
    return (int(got) if got else brief), ("goal %s records task %s, but task %s lists it" % (slug, got, brief) if got and brief and int(got) != brief else "")


def asks(root, now=None):
    """Today's asks of the owner from the repo's own records, or None when the file does not read here. Not counted: a relayed or delegated row, an approval."""
    path = auto.owner_words_path(root)
    if not os.path.exists(path):
        return None
    day, out = time.strftime("%Y-%m-%d", time.localtime(now or time.time())), []
    for r in auto.owner_rows(root):
        try:
            at = datetime.datetime.strptime(r[1], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).astimezone()
            said = " ".join(str(json.loads(r[3])).split())
        except (ValueError, TypeError):
            continue
        if at.strftime("%Y-%m-%d") == day and not r[2].startswith("operation-top") and not re.match(r"(approve|reject)\b|merge\s+#?\d+", said, re.I):
            out.append((r[0], clean(said)[:160]))
    return out


def mark(run, branches):
    """≈ a goal past its pr step, with no pr link of its own, whose branch loop/<slug> a text search of the merged pull requests found; ❓ not found (or gh did not answer); no mark for a linked, merged or not-yet-at-pr goal."""
    if not run or run.get("pr") or graph.merged(run) or not (run.get("step") in PAST or run.get("status") == "done"):
        return ""
    return "≈" if branches is not None and "loop/" + str(run.get("slug")) in branches else "❓"
