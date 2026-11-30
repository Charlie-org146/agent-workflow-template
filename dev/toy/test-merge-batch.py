#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-release/scripts/wiki.py skills/workflow-monitoring/scripts/replan.py skills/workflow-monitoring/scripts/graph.py
"""DEL-15, batch merge: ready goals with disjoint touches group into batches of 3 or 4; a failing batch splits to name the culprit."""
import json
import os
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
script = os.path.join(here, "..", "..", "skills", "workflow-release", "scripts", "wiki.py")
sys.path.insert(0, os.path.dirname(script))
import wiki as mergebatch  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


goals = [("a", ["x"]), ("b", ["y"]), ("c", ["z"]), ("d", ["w"]), ("e", ["x/1"])]
names = [[slug for slug, _ in batch] for batch in mergebatch.group(goals, 3)]
check(names == [["a", "b", "c"], ["d", "e"]], "ready goals group into batches of 3 whose touches overlap none of their batch-mates: %s" % names)
check([len(b) for b in mergebatch.group([(str(i), [str(i)]) for i in range(9)], 9)] == [4, 4, 1], "a batch holds at most 4 goals")
check(mergebatch.group([("p", ["a"]), ("q", [])], 3) == [[("p", ["a"])], [("q", [])]], "a goal with no touches overlaps everything and batches alone")
check(mergebatch.culprits(["a", "b", "c"], lambda part: True) == [], "a batch of 3 passing goals has no culprit and merges together")
seen = []
found = mergebatch.culprits(["a", "b", "c", "d"], lambda part: seen.append(list(part)) or "c" not in part)
check(found == ["c"] and len(seen) <= 6, "a failing batch splits and names the one culprit in a few checks: %s after %d" % (found, len(seen)))
both = mergebatch.culprits(["a", "b", "c"], lambda part: not ("a" in part and "c" in part))
check(both == ["a+b+c"], "a failure between goals that pass alone is named for the whole batch, not hidden: %s" % both)
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["git", "init", "-q", tmp], check=True)
    runs = os.path.join(tmp, ".git", "loop", "runs")
    os.makedirs(runs)
    for slug, touches, extra in (("g1", ["skills/a"], {}), ("g2", ["skills/b"], {}), ("g3", ["skills/c"], {}), ("g4", ["skills/d"], {"hold_at": "now"}),
                                 ("g5", ["skills/a/x"], {}), ("g6", ["skills/e"], {"status": "running"})):
        with open(os.path.join(runs, slug + ".json"), "w") as handle:
            json.dump(dict({"slug": slug, "status": "done", "pr": "https://example.test/pull/1", "touches": touches}, **extra), handle)
    out = subprocess.run([sys.executable, script, "batch", "plan"], cwd=tmp, capture_output=True, text=True).stdout.splitlines()
    check(out == ["BATCH 1: g1, g2, g3", "BATCH 2: g5"], "plan lists the ready, unheld goals in batches and leaves held and running goals out: %s" % out)
    os.chdir(here)
# The merge slot (#5309): a goal whose lane finished (PR open) no longer holds it; a running lane still does; the wait names and refuses.
sys.path.insert(0, os.path.join(here, "..", "..", "skills", "workflow-monitoring", "scripts"))
import graph  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    runs = os.path.join(tmp, "runs")
    os.makedirs(runs)
    record = lambda slug, **kv: json.dump(dict({"slug": slug}, **kv), open(os.path.join(runs, slug + ".json"), "w"))
    graph.pr_queue("hold", runs, "a")
    time.sleep(0.05)
    graph.pr_queue("hold", runs, "b")
    record("a", status="running")
    check(graph.pr_queue("before", runs, "b") == "a", "a goal whose lane is still running keeps the slot: b waits for a")
    record("a", status="done", pr="https://example.test/pull/1")
    check(graph.pr_queue("before", runs, "b") == "", "a goal whose lane finished (PR open) does not hold the slot: b does not wait")
    check(not os.path.exists(os.path.join(runs, "..", "pr-slots", "a")), "and its slot file is gone")
    graph.pr_queue("free", runs, "b")
    graph.pr_queue("hold", runs, "c")
    os.environ.update(LOOP_SLOT_POLL="0.05", LOOP_MERGE_LOCK_SECONDS="2")
    record("c", status="running")
    graph.pr_queue("hold", runs, "d")
    live = [True]

    def keep():  # the holder's lane keeps its slot fresh while it runs
        while live[0]:
            graph.pr_queue("hold", runs, "c")
            time.sleep(0.1)
    threading.Thread(target=keep, daemon=True).start()
    try:
        graph.pr_queue("wait", runs, "d")
        check(False, "a wait behind a running lane refuses past LOOP_MERGE_LOCK_SECONDS")
    except SystemExit as error:
        check("REFUSED" in str(error) and "c's pr lane" in str(error), "a wait behind a running lane refuses past LOOP_MERGE_LOCK_SECONDS, naming it: %s" % error)
    live[0] = False
# Line 3 (v110-gate-hygiene): batch_ready itself holds a goal with no cover claim by the local check, as outside a batch.
import importlib.util  # noqa: E402
import types  # noqa: E402
import importlib  # noqa: E402

sys.path.insert(0, os.path.join(here, "..", "..", "skills", "workflow-release", "scripts"))
import autorelease as ar  # noqa: E402

spec = importlib.util.spec_from_file_location("machines", os.path.join(here, "..", "..", "skills", "workflow-monitoring", "scripts", "machines.py"))
machines = importlib.util.module_from_spec(spec)
spec.loader.exec_module(machines)
with tempfile.TemporaryDirectory() as tmp:
    git = lambda *a: subprocess.run(["git", "-C", tmp, "-c", "user.email=t@t", "-c", "user.name=t"] + list(a), capture_output=True, text=True, check=True).stdout.strip()
    git("init", "-q")
    git("commit", "-q", "--allow-empty", "-m", "c")
    head = git("rev-parse", "HEAD")
    runs = os.path.join(tmp, ".git", "loop", "runs")
    os.makedirs(runs)
    view = json.dumps({"state": "OPEN", "headRefOid": head, "headRefName": "loop/g1", "statusCheckRollup": [{"name": "x", "conclusion": "SUCCESS", "status": "COMPLETED"}]})
    fake = types.SimpleNamespace(run=lambda argv, *a, **k: types.SimpleNamespace(returncode=0, stdout=view, stderr=""),
                                 ar=types.SimpleNamespace(mergeable=ar.mergeable, stage_part=lambda *a: None, go_gate=ar.go_gate))
    ar.sibling = lambda name: (types.SimpleNamespace(required_checks=lambda top, base: ([], [])), None)  # the rules call needs GitHub
    state = {"slug": "g1", "status": "done", "pr": "https://example.test/pull/1", "release_part": "patch"}
    info, why = machines.batch_ready(fake, tmp, "main", state)
    check(info is None and "CI_LOCAL_MISSING" in why, "a batch member with no run record and no cover claim merges alone, held by the local check: %s" % why[:70])
    json.dump({"claim": {"head": head, "result": "9 passed, 0 failed, 0 unproven"}}, open(os.path.join(runs, "g1.cover.json"), "w"))
    info, why = machines.batch_ready(fake, tmp, "main", state)
    check(info is not None and not why, "the same member with a passing local run on this head joins the batch: %s" % why[:70])
    held = machines.batch_ready(fake, tmp, "main", dict(state, read_checks={"review": ["review full 2"]}))
    check(held[0] is None and "review reads" in held[1], "a goal with recorded review reads is not batched (the single-goal merge.py runs that gate): %s" % held[1])
    # a step with no CHECK rows must leave no read_checks, so the batch guard sees only goals with review checks
    sys.path.insert(0, os.path.join(here, "..", "..", "skills", "workflow-delivery", "scripts"))
    plain = dict(state)
    sys.modules.pop("reads", None)
    readmod = importlib.import_module("reads")
    readmod.record(plain, "build", "STEP: done\n", "t")
    readmod.record(plain, "qa", "CHECK: red-team full 2\nSTEP: done\n", "t")
    oldg = dict(state)
    readmod.record(oldg, "review", "CHECK: review full 2\nREAD: all of it\n", "t")
    check("read_checks" not in oldg and machines.batch_ready(fake, tmp, "main", oldg)[0] is not None, "an old goal (no reads_from) with a review CHECK row is recorded as nothing and is batched, as on main")
    ok = machines.batch_ready(fake, tmp, "main", plain)
    check("read_checks" not in plain and ok[0] is not None, "a goal whose steps carried no CHECK rows is batched (the guard is not tripped by an empty record): %s" % ok[1])
    state["slug"] = ""
    os.remove(os.path.join(runs, "g1.cover.json"))
    info, why = machines.batch_ready(fake, tmp, "main", state)
    check(info is None and "CI_LOCAL_MISSING" in why, "a state with no slug takes it from the loop/ head ref and is still held by the local check: %s" % why[:70])
if not failed:
    print("PASS: #5309: a finished lane releases the merge slot")
    print("PASS: DEL-15: a batch of 3 passing goals merges together and a failing batch splits to name the culprit")
sys.exit(1 if failed else 0)
