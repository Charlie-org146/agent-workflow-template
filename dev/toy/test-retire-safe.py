#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/dlf.py skills/workflow-delivery/scripts/safety_scan.py skills/workflow-delivery/scripts/owner_gate.py skills/workflow-delivery/scripts/guards.py
"""retire-safe: the safety classes are money, deleting what cannot be restored, and a test loosened or deleted. A security-settings
item no longer stops a start and opens no finding; a money item still does; a loosened test still opens a finding; a private name or
key-shaped value is still withheld and waits; a held PENDING (owner_gate's full seven-class scan) is never auto-approved and moves on
only by goal.py answer (the same guards.cmd_answer). No network, a throwaway repo."""
import json
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-delivery", "scripts"))
home = tempfile.mkdtemp()
open(os.path.join(home, "names"), "w").write("zz-dummy-private-name\n")
os.environ.update(HOME=home, USERPROFILE=home, GIT_CONFIG_NOSYSTEM="1", LOOP_PRIVATE_NAMES=os.path.join(home, "names"))
import dlf  # noqa: E402
import guards  # noqa: E402
import safety_scan as sc  # noqa: E402
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


# H8: names the retire-safe code adds fall back to what the old code has, so on the old code these checks FAIL on behaviour, never crash
item = getattr(sc, "item_classes", sc.text_classes)
ALL = getattr(dlf, "ALL_SAFETY", dlf.SAFETY)
RETIRED = getattr(dlf, "RETIRED", ("security and sandbox settings", "private data", "steward merges"))
KEPT = ("deleting what cannot be restored", "money", "a test loosened or deleted")
check(dlf.SAFETY == KEPT, "retire-safe: the safety classes are exactly money, deleting what cannot be restored and a test loosened or deleted")
# done line 3: a security-settings item no longer stops a start; a money item still does
check(item("edit settings.json and widen the sandbox permission mode", paths=[".claude/settings.json"]) == [],
      "a security-settings item raises no start-review class")
check(item("pay the invoice for the paid plan") == ["money"], "a money item still raises its class")
check(item("force-push over the branch history") == ["deleting what cannot be restored"], "an unrecoverable delete still raises its class")
check(item("steward merge the PR; the plan changes what the feature promises; leak a private name") == [], "steward, promise and private-data words raise no class")
# done line 2/3: a loosened test still opens a finding; settings, secret and promise changes in a diff do not
LOOSE = "diff --git a/tests/a_test.py b/tests/a_test.py\n--- a/tests/a_test.py\n+++ b/tests/a_test.py\n@@ -1 +1 @@\n-    assert total == 3\n+    assert total >= 0\n"
check(dlf.classify("test", "a test failed", diff=LOOSE) == dlf.SAFETY[2] and dlf.SAFETY[2] in sc.diff_classes(LOOSE), "a loosened test is still a class and a diff finding")
SET = "diff --git a/.claude/settings.json b/.claude/settings.json\n--- a/.claude/settings.json\n+++ b/.claude/settings.json\n@@ -1 +1 @@\n-{}\n+{\"a\": 1}\n"
check(sc.diff_classes(SET) == {}, "a settings-file change opens no diff finding")
check(sc.diff_classes("diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n+key = 'AKIA" + "A" * 16 + "'\n") == {}, "a secret-shaped added line opens no class")
# a class that left is `other`, never unclassifiable; the page-review item class stays accepted
for gone in RETIRED:
    check(dlf.classify("break", "a break", paths=["x.py"], cls=gone) == "other", "a recorded retired class is other: %s" % gone)
# plan G2: the page-review class (PROMISE) is NOT aliased: a requirement-change item keeps its class and still approves
PROMISE = dlf.ALL_SAFETY[5] if hasattr(dlf, "ALL_SAFETY") else "a change to what a feature promises"
check(PROMISE not in RETIRED and PROMISE not in getattr(dlf, "ALIAS", {}), "G2: the page-review class is not a retired name and has no alias")
try:
    import start_answer as sa  # noqa: E402
    kept = sa.checked(home, [{"class": PROMISE, "action": "change AB-1", "files": [], "recommend": "refuse",
                              "page": "docs/wiki/F.md", "id": "AB-1", "text": "new text"}])
except BaseException as err:  # an old or broken build must fail this check, never crash the toy
    kept = [{"class": "crashed: %s" % type(err).__name__}]
check(kept[0]["class"] == PROMISE and kept[0].get("id") == "AB-1", "G2: a requirement-change item keeps its page-review class: %s" % kept[0]["class"])
check(dlf.classify("break", "a break", paths=["x.py"], cls=PROMISE) == "other", "G2: the page-review class as a stop's label is other, never a wait")
# the private-name refusal stays: text withheld, a wait that names no text
tmp = os.path.join(home, "repo")
os.makedirs(os.path.join(tmp, ".loop"))
json.dump({}, open(os.path.join(tmp, ".loop", "config.json"), "w"))
check(dlf.safe(tmp, "touch zz-dummy-private-name") == "text withheld", "a configured private name is still withheld")
said = dlf.settle(tmp, tmp, "gp", "break", "x", "the plan names zz-dummy-private-name", "accept", "keep", paths=["a.py"])
check(said[0] == "wait" and "zz-dummy" not in said[1] and "text withheld" in said[1], "a private name in a stop's text still waits and is not printed: %s" % said[1][:90])
KEY = "AKIA" + "B" * 16


class Fit:
    @staticmethod
    def plan_ahead(state, state_dir, step):
        return True

    @staticmethod
    def branch_diff(g):
        return ""


class G:
    fit = Fit

    @staticmethod
    def root():
        return tmp

    @staticmethod
    def state_dir():
        return tmp


check(dlf.ahead_ok(G, {"slug": "s", "touches": ["a.py"]}, "plan", ["key = " + KEY], "") is False, "an approve-ahead never takes a key-shaped PENDING")
check(dlf.ahead_ok(G, {"slug": "s", "touches": ["a.py"]}, "plan", ["pick a name"], "") is True, "an approve-ahead still takes a plain PENDING (negative control)")
# H5/H8: owner_gate keeps the full seven-class scan; a held PENDING is never auto-approved and moves on only by goal.py answer
full = sc.text_classes("approve the sandbox permission change")  # no try: a crash here must not pass as the hold
check("security and sandbox settings" in full and ALL[2] in full and len(ALL) == 7, "text_classes keeps the full seven-class scan")
check(dlf.safety_named(["approve the sandbox permission change"]) is True, "owner_gate holds a security-word PENDING (so it is never auto-approved)")
check(dlf.safety_named(["pick a name"]) is False, "a plain PENDING is not held by owner_gate (negative control)")


class AnswerG:
    def __init__(self):
        self.state = {"slug": "gw", "status": "waiting", "waiting": "a security-word pending", "refusals": {}}
        self.saved = None

    def load(self, slug):
        return self.state

    def save(self, state, note=None):
        self.saved = note

    def no(self, text):
        raise SystemExit(text)


class Args:
    slug = "gw"


ag = AnswerG()
code = guards.cmd_answer(ag, Args)
check(code == 0 and ag.state["status"] == "running" and ag.saved == "answered", "a held goal moves on only through goal.py answer (guards.cmd_answer): it was waiting and is running")
ag2 = AnswerG()
ag2.state["status"] = "running"
try:
    guards.cmd_answer(ag2, Args)
    ok = False
except SystemExit:
    ok = True
check(ok, "answer refuses a goal that is not waiting (negative control)")
sys.exit(1 if failed else 0)
