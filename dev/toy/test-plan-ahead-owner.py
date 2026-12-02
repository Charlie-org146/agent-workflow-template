#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/dlf.py skills/workflow-delivery/scripts/fit_budget.py
"""plan-ahead-owner: with auto_approve false, dlf.autoapprove approves a PENDING through plan_ahead only when the owner's answer is recorded
and the PENDING is neither a safety class nor unclassifiable; an owner-only PENDING is never approved through plan_ahead. Calls the real
dlf.autoapprove with a stub goal module and deliver-first off for the goal, so only the plan_ahead term decides. No network."""
import json
import os
import sys
import tempfile
from types import SimpleNamespace

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
for skill in ("delivery", "monitoring"):
    sys.path.insert(0, os.path.join(root, "skills", "workflow-" + skill, "scripts"))
sys.dont_write_bytecode = True
import dlf  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


top = tempfile.mkdtemp()
os.makedirs(os.path.join(top, ".loop"))
json.dump({"deliver_first": {"goal": {"g": False}}}, open(os.path.join(top, ".loop", "config.json"), "w"))
state = {"slug": "g", "touches": ["skills/a/b.py"]}
BENIGN = "pick the name of the new helper"
OWNER = "the owner decides whether to delete the repo backup"
UNKNOWN = "choose"


def approve(text, answered, auto=False, step="plan", paths=None):
    calls = []

    def plan_ahead(st, runs, s):
        calls.append(s)
        return answered and s == "plan"

    mod = SimpleNamespace(root=lambda: top, state_dir=lambda: top, fit=SimpleNamespace(plan_ahead=plan_ahead, branch_diff=lambda g: ""))
    st = dict(state, touches=state["touches"] if paths is None else paths)
    return dlf.autoapprove(mod, st, [text], step, {"auto_approve": True} if auto else {"auto_approve": False}, "pending"), calls


got, _ = approve(BENIGN, answered=True)
check(got is True, "positive control: auto_approve false, answer recorded, a benign classifiable PENDING at plan is approved ahead")
got, _ = approve(BENIGN, answered=False)
check(not got, "auto_approve false and no recorded answer: the step stays held")
got, _ = approve(OWNER, answered=True)
check(not got, "auto_approve false, answer recorded, an owner-class (safety) PENDING at plan stays held")
got, _ = approve(UNKNOWN, answered=True, paths=[])
check(not got, "auto_approve false, answer recorded, an unclassifiable PENDING (no paths, no diff) stays held")
got, _ = approve(BENIGN, answered=True, step="build")
check(not got, "negative control: another step is not approved ahead")
got, calls = approve(OWNER, answered=False, auto=True)
check(got is False and calls == [], "auto_approve true no longer approves an owner-naming PENDING (owner-pending-never-auto-2); plan_ahead is still not what decides it")
got, calls = approve(BENIGN, answered=True, auto=True)
check(got is True, "auto_approve true with a benign PENDING is unchanged")
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
