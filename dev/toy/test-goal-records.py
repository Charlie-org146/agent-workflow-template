#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/records.py skills/workflow-delivery/scripts/guards.py skills/workflow-delivery/scripts/flow_steps.py skills/workflow-delivery/scripts/dlf.py skills/workflow-delivery/scripts/fit_budget.py
# reads: skills/workflow-docs/scripts/pagelock.py skills/workflow-docs/scripts/docs.py skills/workflow-docs/scripts/prd.py skills/workflow-docs/scripts/render.py skills/workflow-docs/scripts/milestones.py
# reads: skills/workflow-monitoring/scripts/auto.py skills/workflow-health/scripts/controls.py skills/workflow-health/scripts/rules.py
"""v120-goal-records: a goal keeps a plan record and a review record on its branch, a passed ETA is never edited silently, and a page has one writer.

Calls the real functions in throwaway git repos: no model, no network.
1. A plan with no committed plan record, or one that names no done line by number, is refused; a committed one that names each is accepted.
2. A review with no committed record (PASS or FAIL and its reasons) is refused; a committed one is accepted.
3. A review reply is never moved over an earlier `.last` unless the review record is committed, and then the earlier one is kept.
4. A stored ETA edited from its frozen figure is found (ETA_EDITED); a goal file and a run record that name two ETAs show ETA_DRIFT with both figures.
5. A second writer of one page is refused naming the holder; a stale lock is named and kept; the same process nests; the lock is given back.
The toy exits 0 only when every case passed."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
for skill in ("delivery", "monitoring", "docs", "health"):
    sys.path.insert(0, os.path.join(root, "skills", "workflow-" + skill, "scripts"))
import records  # noqa: E402
import auto  # noqa: E402
import pagelock  # noqa: E402
import controls  # noqa: E402
import rules  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def git(top, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
    done = subprocess.run(["git", "-C", top, "-c", "commit.gpgsign=false"] + list(args), capture_output=True, text=True, env=env)
    if done.returncode:
        raise SystemExit("git %s failed: %s" % (" ".join(args), done.stderr))
    return done.stdout.strip()


def put(top, rel, text):
    path = os.path.join(top, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def commit(top, message):
    git(top, "add", "-A")
    git(top, "commit", "-q", "-m", message)


def refused(call):
    try:
        call()
    except SystemExit as stop:
        return str(stop.code)
    return ""


GOAL = "# G\n\n- Slug: g1\n- ETA: 45 active minutes (toy)\n\n## Done lines\n\nFrozen.\n\n1. First.\n2. Second.\n3. Third.\n\n## Verify by hand\n"
base = tempfile.mkdtemp(prefix="goal-records-")
try:
    top = os.path.join(base, "repo")
    os.makedirs(top)
    git(top, "init", "-q", "-b", "main")
    put(top, ".loop/goals/g1.md", GOAL)
    commit(top, "goal")
    check(records.done_numbers(top, "g1") == [1, 2, 3], "the done line numbers are read from the goal file at HEAD")

    # 1. the plan record
    bad = records.plan_record(top, "g1")
    check(bool(bad) and bad[2] == "PLAN_UNRECORDED", "a plan with no committed plan record is refused")
    put(top, ".loop/goals/g1.plan.md", "# Plan\n\nTest for done line 1 and done line 2.\n")
    bad = records.plan_record(top, "g1")
    check(bool(bad), "a plan record that is only on disk (not committed) does not count")
    commit(top, "plan")
    bad = records.plan_record(top, "g1")
    check(bool(bad) and "3" in bad[0], "a committed plan that names no done line 3 is refused, naming it")
    put(top, ".loop/goals/g1.plan.md", "# Plan\n\nTest for done line 1 and done line 2.\n\nTest for each done line:\n- 3: the third row\n")
    commit(top, "plan 2")
    check(records.plan_record(top, "g1") is None, "a committed plan that names each done line is accepted")

    # 2. the review record
    bad = records.review_record(top, "g1")
    check(bool(bad) and bad[2] == "REVIEW_UNRECORDED", "a review with no committed review record is refused")
    put(top, ".loop/goals/g1.review.md", "PASS\n")
    commit(top, "review one line")
    check(bool(records.review_record(top, "g1")), "a review record with no reason line is refused")
    put(top, ".loop/goals/g1.review.md", "PASS\nEach done line has its row.\n")
    commit(top, "review")
    check(records.review_record(top, "g1") is None, "a committed review record with PASS and its reasons is accepted")

    # 3. the rotation of a review reply
    runs = os.path.join(base, "runs")
    os.makedirs(runs)
    reply = os.path.join(runs, "g1.review.txt")

    def pair(first, second):
        for path, text in ((reply + ".last", first), (reply, second)):
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
    other = os.path.join(base, "repo2")
    os.makedirs(other)
    git(other, "init", "-q", "-b", "main")
    put(other, "README.md", "x\n")
    commit(other, "x")
    pair("earlier review\n", "newer review\n")
    why = refused(lambda: records.rotate(reply, "review", other, "g1", True))
    check("REVIEW_UNRECORDED" in why, "a review reply is not moved over an earlier one when no review record is committed")
    check(open(reply + ".last", encoding="utf-8").read() == "earlier review\n" and os.path.exists(reply), "the earlier review reply is kept where it was")
    pair("earlier review\n", "newer review\n")
    check(refused(lambda: records.rotate(reply, "plan", other, "g1", True)) == "" and open(reply + ".last", encoding="utf-8").read() == "newer review\n",
          "a reply of another step rotates as before")
    pair("earlier review\n", "newer review\n")
    check(refused(lambda: records.rotate(reply, "review", other, "g1", False)) == "", "a goal the records rule does not bind rotates as before")
    pair("earlier review\n", "newer review\n")
    check(refused(lambda: records.rotate(reply, "review", top, "g1", True)) == "", "with the review record committed the rotation goes on")
    check(open(reply + ".last", encoding="utf-8").read() == "newer review\n" and open(reply + ".last.1", encoding="utf-8").read() == "earlier review\n",
          "the earlier review reply is kept as .last.1, not lost")

    # 4. the stored ETA
    check(auto.eta_edited({"eta": {"minutes": 30, "first": 20}}) == (20, 30), "a stored ETA edited from its frozen figure is found (ETA_EDITED)")
    check(auto.eta_edited({"eta": {"minutes": 30, "first": 30}, "eta_extend": [{"by": 15, "record": "o1"}]}) is None, "an owner extension is not an edit")
    check(auto.eta_edited({"eta": {"minutes": 30}}) is None, "a record frozen before the figure was kept is never refused")
    check(auto.eta_drift({"slug": "g1", "worktree": top, "eta": {"minutes": 30}}) == (45, 30), "the goal file and the run record naming two ETAs show ETA_DRIFT with both figures")
    check(auto.eta_drift({"slug": "g1", "worktree": top, "eta": {"minutes": 45}}) is None, "equal ETAs show no drift")
    for rule in ("eta-edited", "eta-drift"):
        check(rule in controls.CONTROLS and rule in rules.FUNCTIONS, "health has %s with its negative control" % rule)

    # 5. one writer per page
    page = os.path.join(top, "docs", "wiki", "Page.md")
    os.makedirs(os.path.dirname(page))
    lock, key = pagelock.lock_path(page)
    check(key == "docs/wiki/page.md", "the lock is keyed by the page's repo-relative path")
    with pagelock.held(page):
        check(os.path.exists(lock), "a writer holds a lock file while it writes")
        with pagelock.held(page):
            check(True, "the same process nests")
        check(os.path.exists(lock), "the inner writer leaves the lock to the outer one")
    check(not os.path.exists(lock), "the lock is given back on exit")
    try:
        with pagelock.held(page):
            raise ValueError("boom")
    except ValueError:
        pass
    check(not os.path.exists(lock), "the lock is given back when the writer fails")
    with open(lock, "w", encoding="utf-8") as handle:
        handle.write("worker pid 4242 at 100")
    why = refused(lambda: pagelock.held(page).__enter__())
    check("PAGE_WRITER" in why and "worker pid 4242" in why, "a second writer is refused, naming the holder")
    check(os.path.exists(lock), "a refused writer leaves the holder's lock alone")
    old = time.time() - pagelock.LIMIT - 60
    os.utime(lock, (old, old))
    why = refused(lambda: pagelock.held(page).__enter__())
    check("stale" in why and lock in why and os.path.exists(lock), "a stale lock is named in the refusal and not taken over")
    os.remove(lock)
    with pagelock.held(page):
        pass
    check(not os.path.exists(lock), "once the holder is gone the next writer passes")
finally:
    shutil.rmtree(base, ignore_errors=True)

print("")
print("goal-records: %d failed" % len(failed) if failed else "goal-records: all passed")
sys.exit(1 if failed else 0)
