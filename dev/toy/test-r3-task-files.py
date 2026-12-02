#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/task_record.py .loop/tasks/task-28.md .loop/tasks/task-29.md .loop/tasks/task-30.md
"""The task 28-30 files carry their Release, Goals, Page line and one Lines line per goal, and task_record reads them: a fixture
page is built from the committed Lines lines, a throwaway repo gets the task files with the Page line's sha swapped for the
fixture's, and covers() is run on EVERY goal, then on wrong-sha, wrong-record and removed-Lines cases. The real page and ledger
are never read; fixtures live in a temp dir outside the repo. No network."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-delivery", "scripts"))
sys.dont_write_bytecode = True
import task_record as tr  # noqa: E402

PAGE_SHA = "9c3d47afe2b15a43b1a148c90de8bccbf91f8e0fe2c87ced1167379abfda3ce0"
home = tempfile.mkdtemp()
os.environ.update(HOME=home, USERPROFILE=home, GIT_CONFIG_NOSYSTEM="1")
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    ok or failed.append(text)


def covers_result(res):
    return res[0] == "covered"


tasks = {}
for n in (28, 29, 30):
    path = os.path.join(root, ".loop", "tasks", "task-%d.md" % n)
    tasks[n] = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    text = tasks[n]
    check("- Release: v1.1.0" in text, "task-%d holds Release v1.1.0" % n)
    check("- Page: tasks-28-30 | %s | o1266" % PAGE_SHA in text, "task-%d holds the exact Page line" % n)
    goals = re.search(r"^- Goals: (.*)$", text, re.M)
    goals = [g.strip() for g in goals.group(1).split(",")] if goals else []
    lines = tr.approved_lines(text)
    check(bool(goals) and set(goals) <= set(lines) and len(lines) == 12 and all(lines.values()), "task-%d lists its own goals and carries a parseable Lines line for all 12 page goals" % n)
    tasks[n] = (text, goals, lines)


check(len({json.dumps(tasks[n][2], sort_keys=True) for n in tasks}) == 1, "all three files carry the same 12 Lines entries")
check(sum(len(tasks[n][1]) for n in tasks) == 12 and len({g for n in tasks for g in tasks[n][1]}) == 12, "the Goals lines list 12 goals between them, each on exactly one file")


def build(name, mutate=None, row_ids=None, sha_swap=None):
    top = os.path.join(home, name)
    os.makedirs(os.path.join(top, ".loop", "tasks"))
    os.makedirs(os.path.join(top, ".git", "loop"))
    subprocess.run(["git", "init", "-q", top], check=True)
    page = "# made-up page\n\n"
    for g, got in tasks[28][2].items():
        page += "**Goal `%s`, done lines:**\n%s\n\n" % (g, "\n".join(got or []))
    raw = page.encode()
    sha = hashlib.sha256(raw).hexdigest()
    copy = os.path.join(home, name + "-page.md")
    open(copy, "wb").write(raw)
    ids = {}
    for n, (text, goals, lines) in tasks.items():
        body = text.replace(PAGE_SHA, sha_swap or sha)
        if mutate:
            body = mutate(n, body)
        open(os.path.join(top, ".loop", "tasks", "task-%d.md" % n), "w", encoding="utf-8").write(body)
    with open(os.path.join(top, ".git", "loop", "owner-words.tsv"), "w", encoding="utf-8") as out:
        for n in (28, 29, 30):
            out.write("\t".join(["o1266" if False else "o1266", "2026-12-01T00:00:00Z", "operation", '"fixture words"',
                                 row_ids or "task-28,task-29,task-30,sha256:%s" % sha[:12]]) + "\n")
            break
    open(os.path.join(top, ".git", "loop", "config.local.json"), "w").write(json.dumps({"task_page_copies": {sha: copy}}))
    return top


def frozen_of(n, g):
    return tasks[n][2][g]


def mutate_one(target, goal):
    def fn(n, body):
        if n != target:
            return body
        mark = "- Lines %s: [\"" % goal
        at = body.index(mark) + len(mark)
        return body[:at] + ("X" if body[at] != "X" else "Y") + body[at + 1:]
    return fn


top = build("good")
for n, (text, goals, lines) in tasks.items():
    for g in goals:
        got = tr.covers(top, g, frozen_of(n, g))
        check(covers_result(got) and got[1] == "o1266", "covers() is covered by o1266 for goal %s of task-%d" % (g, n))
for n, (text, goals, lines) in tasks.items():
    for g in goals:
        check(tr.tasks_of(top, g) == ["task-%d" % n] and tr.covers(top, g, frozen_of(n, g))[0] == "covered", "goal %s opens only through task-%d.md" % (g, n))
check(tr.covers(top, "not-a-goal", ["1. x"])[0] == "none", "a goal in no Goals line refuses")
check(tr.covers(top, "findings-count", frozen_of(28, "green-l1-cover"))[0] == "differs", "task-29's goal does not take task-28's lines")
check(all(tr.covers(top, g, frozen_of(n, g)[:-1] or ["x"])[0] == "differs" for n, (t, gs, l) in tasks.items() for g in gs),
      "frozen lines that miss one line are 'differs' for every goal")
first = tasks[28][1][0] if tasks[28][1] else "none"
good_lines = frozen_of(28, first) if first != "none" else ["x"]

top = build("sha")
check(tr.covers(top, first, good_lines)[0] == "covered", "control: the fixture covers the first goal")
top = build("wrongsha", sha_swap="0" * 64)
check(tr.covers(top, first, good_lines)[0] == "none", "a wrong Page sha covers nothing")
top = build("wrongrec", row_ids="task-28,sha256:000000000000")
check(tr.covers(top, first, good_lines)[0] == "none", "a record without the page's sha token covers nothing")
top = build("norec", row_ids="task-99,sha256:%s" % hashlib.sha256(b"x").hexdigest()[:12])
check(tr.covers(top, first, good_lines)[0] == "none", "a record that names no task of these files covers nothing")
top = build("nolines", mutate=lambda n, body: re.sub(r"^- Lines .*\n", "", body, count=1, flags=re.M) if n == 28 else body)
check(tr.covers(top, first, good_lines)[0] != "covered", "task-28 with its first Lines line removed no longer covers its first goal")

top = build("twice", mutate=lambda n, body: body.replace("- Goals: ", "- Goals: findings-count, ", 1) if n == 28 else body)
got = tr.covers(top, "findings-count", frozen_of(29, "findings-count"))
check(got[0] == "none" and "is on 2 task files" in got[1], "a goal listed on two task files refuses (is on 2 task files)")
check(tr.covers(top, "green-l1-cover", frozen_of(28, "green-l1-cover"))[0] == "covered", "the other goals of the same files still open")

for target in (28, 29, 30):
    for goal in ("green-l1-cover", "findings-count", "rls5-spec"):
        top = build("mut-%d-%s" % (target, goal), mutate=mutate_one(target, goal))
        own = [g for g in tasks[target][1] if tr.covers(top, g, frozen_of(target, g))[0] == "covered"]
        rest = [g for n, (t, gs, l) in tasks.items() if n != target for g in gs if tr.covers(top, g, frozen_of(n, g))[0] != "covered"]
        check(not own and not rest, "changing one Lines entry (%s) in task-%d.md refuses that file's goals and no other task's" % (goal, target))

sys.exit(1 if failed else 0)
