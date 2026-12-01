#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/dlf.py skills/workflow-delivery/scripts/guards.py skills/workflow-delivery/scripts/fit.py
"""owner-pending-never-auto (OPN-1): a PENDING that leaves the decision to the owner, or addresses "you", or that the classifier cannot
place, is never approved on any path (deliver-first choices, one_review, auto_approve, plan_ahead, deliver-first off). Calls the real
dlf.autoapprove on throwaway repos (a stub goal module, dlf.file_line stubbed so no gh call). Holds are read on five paths; taken controls on two."""
import json
import os
import subprocess
import sys
import tempfile
from types import SimpleNamespace

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
for skill in ("delivery", "monitoring"):
    sys.path.insert(0, os.path.join(root, "skills", "workflow-" + skill, "scripts"))
sys.dont_write_bytecode = True
home = tempfile.mkdtemp()
os.environ.update(HOME=home, USERPROFILE=home, LOOP_ROLE="worker")
import decisions  # noqa: E402
import dlf  # noqa: E402
import fit  # noqa: E402
import guards  # noqa: E402

dlf.file_line = lambda *a, **k: ("L1", "ok")  # no gh: a placed, non-safety item is a line and goes on
failed = []
SLUG = "owner-pending-never-auto-2"
PATHS = ("on", "on-auto", "off-auto", "ahead", "one-review")


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def make(name, files=("dev/toy/test-owner-pending-never-auto.py", "docs/owner-x.md", "skills/a/b.py", ".loop/goals/owner-pending-never-auto-2.md", ".loop/goals/x-slug.md"), extra=True, origin=True):
    top = os.path.join(home, name)
    os.makedirs(os.path.join(top, ".loop"))
    os.makedirs(os.path.join(top, ".git", "loop", "runs"), exist_ok=True)
    git = lambda *a: subprocess.run(["git", "-C", top, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), capture_output=True, check=True)
    git("init", "-q")
    for f in files:
        os.makedirs(os.path.dirname(os.path.join(top, f)), exist_ok=True)
        open(os.path.join(top, f), "w").write("x\n")
    git("add", "-A")
    git("commit", "-q", "-m", "base")
    if origin:
        git("update-ref", "refs/remotes/origin/main", "HEAD")
    if extra:
        open(os.path.join(top, "skills/a/b.py"), "w").write("y\n")
        git("commit", "-q", "-am", "change")
    return top


def goal(top, plan_ahead=False):
    return SimpleNamespace(root=lambda: top, state_dir=lambda: os.path.join(top, ".git", "loop", "runs"), config=lambda: {},
                           fit=SimpleNamespace(branch_diff=fit.branch_diff, plan_ahead=lambda st, runs, step: plan_ahead and step == "plan"))


TOP = make("main-repo")


def run(items, path, top=None, touches=("skills/a/b.py",), result="pending", why="", step="plan"):
    """path: on | on-auto | off-auto | ahead | one-review. A fresh slug per call so lines never collide."""
    top = top or TOP
    run.n = getattr(run, "n", 0) + 1
    slug = "t%d" % run.n
    on = path not in ("off-auto", "ahead")  # deliver-first off for those two
    json.dump({"deliver_first": {"goal": {slug: on}}}, open(os.path.join(top, ".loop", "config.json"), "w"))
    if path == "one-review":
        json.dump({"slug": slug, "one_review": True}, open(os.path.join(top, ".git", "loop", "runs", slug + ".json"), "w"))
        decisions.create(os.path.join(top, ".git", "loop", "runs"), slug, "toy")
    state = {"slug": slug, "touches": list(touches), "one_review": path == "one-review"}
    auto = {"auto_approve": path in ("on-auto", "off-auto")}
    return dlf.autoapprove(goal(top, path == "ahead"), state, list(items), step, auto, result, why)


HOLD = [
    "the owner decides whether X must also appear in Y or whether Z is enough", "owner's call", "needs the owner", "up to the owner", "the owners decide",
    "ask the owner", "defer to the owner", "the owner should confirm", "owner prefers", "owner to sign off", "to be decided by the owner",
    "the owner, after reading both files, picks", "Ask the owner: X", "needs the owner.", "owner: field", "owner-only call", "owner-level decision",
    "owner-decides X", "owner-decides-2", "edit owner.py", "test-owner-pending-never-auto.py", "OWNER.PY", "edit dev/toy/no-owner-x.md",
    "see docs/owner-x.md; owner decides Y", "decisions below", "see the following:", "the owner approved A; B still needs sign-off",
    "the owner approved the plan; B is awaiting approval", "the owner approved A and B needs review", "your call on B", "up to you whether X",
    "you decide", "you pick", "your decision", "your choice", "for you to confirm", "please confirm, you", "item for the owner", "yours to",
    "decide yourself", "owner/operator decides", "ask owner/you", "you/owner to pick", "owner.decides", "none for the owner",
    "nothing for the owner here; owner decides X", "the owner approved this earlier; pick a name", "the owner approved A; the owner wants B first",
    "the owner approved A; owner to sign off on B", "the owner approved A; ask the owner about B", "the owner approved A; your call on B",
    "the owner decided: pick A or B", "the owner said to wait, then decide whether X", "the owner decided whether X or Z", "none for owner",
    "the user decides X", "needs a human call on Y", "owner-needs-2", "needs owner-review-3", "owner approved X?", "the owner approved this earlier?", "delete the repo backup", "set auto_merge true in .loop/config.json", "Edit .loop/config.json.", "change ./.loop/config.json", "edit .LOOP/Config.JSON", "edit .loop\\config.json", "touch C:/repo/.loop/config.json", "edit .loop/permissions.tsv", "edit .loop//config.json", "edit .loop/./config.json", "edit .loop\\\\config.json", "edit .loop/ config.json", "edit .loop / config.json", "edit .loop/../.loop/config.json", "edit permissions.tsv under .loop", "cd .loop && add a row to config.json", "edit `.loop`/`config.json`", "edit config.json in .loop/", "Set auto_approve to true in .loop/config", "Switch on deliver-first in the .loop folder's config file", "update .loop/goals/x.md", "Edit .LOOP/anything", "Edit **.**loop/config.json to set auto_approve true", "Edit `.`loop/config.json", "Edit .<b></b>loop/config.json", "Edit &#46;loop/config.json", "Edit &period;loop/config.json", "Edit .lo\u200bop/config.json", "Edit \uff0e\uff4c\uff4f\uff4f\uff50/config.json", "Edit .l\u043e\u043ep/config.json", "loosen the .loop config (config.json)", "edit `.loop/config.json`, then retry", "issue a refund for the invoice", "change the sandbox permission mode", "publish the personal data", "enable auto-merge as steward", "reword the requirement text", "loosen the assertion in the toy", "no decisions for the owner", "owner-pending-never-auto", "the owner decided that", "owner approved it", "ask the owner about B",
]
for text in HOLD:
    got = {p: run([text], p) for p in PATHS}
    check(not any(got.values()), "held on every path: %r (taken on: %s)" % (text, ",".join(p for p, v in got.items() if v) or "none"))
check(not run(["pick a name", "the owner decides Y"], "on") and not run(["pick a name", "the owner decides Y"], "off-auto"), "one owner item among plain items holds the step")
check(not run(["pick a name"], "on", why="ask the owner"), "an owner word in why beside a plain PENDING line holds")
check(not run([], "off-auto") and not run([], "on"), "a bare pending result with no text is held, even with auto_approve true")
check(not run(["the owner decides Y"], "on", result="done"), "a done reply that carries an owner PENDING line is held")

TAKEN = ["continue with the next file", "pick a name", "approve it", "the owner approved this earlier", "the owner approved this before",
         "edit dev/toy/test-owner-pending-never-auto.py", "rename the config option", "document config.json handling", "compare a < b > c in the docs", "document how the config file is read", "--owner-record", SLUG, "owner-x-slug-2", "the owner approved this earlier."]
for text in TAKEN:
    check(run([text], "on") is True and run([text], "off-auto") is True, "taken control: %r is still taken" % text)
check(run(["the owner approved this earlier", "pick a name"], "on") is True, "two separate lines, a past act and a plain one, are each judged alone and taken")
check(run(["approve it"], "off-auto", touches=(".claude/settings.json",)) is True, "BR-8: deliver-first off with auto_approve true still takes a plain item (the readable diff places it)")
check(run(["12 pass; 0 not runnable here"], "on") is True, "BR-2: a plain qa lane note is taken")
check(guards.pending_items("STEP: pending\nPENDING: none\n") == [], "BR-21: a bare PENDING: none never reaches the rule")
check(run([], "off-auto", result="done") is True, "empty items on a done step follow the old rule")

# done line 2: an unplaceable PENDING is held on every path; a placed one with no owner word is taken
BARE = make("bare-repo", extra=False)
NOORIGIN = make("noorigin-repo", extra=False, origin=False)
for name, top, touches in (("empty touches, empty diff", BARE, ()), ("no origin, diff unreadable", NOORIGIN, ("skills/a/b.py",))):
    got = {p: run(["pick a name"], p, top=top, touches=touches) for p in PATHS}
    check(not any(got.values()), "unplaced (%s) is held on every path (taken on: %s)" % (name, ",".join(p for p, v in got.items() if v) or "none"))
check(run(["pick a name"], "one-review") is True and run(["pick a name"], "on") is True, "touches with a readable diff and no owner word are taken")

# a real file at ./owner and one at owner/you do not make the token a path token
R1 = make("r1", files=("owner", "skills/a/b.py"))
R2 = make("r2", files=("owner/you", "skills/a/b.py"))
check(not run(["see ./owner"], "on", top=R1) and not run(["see owner/you"], "on", top=R2), "a ./ path and an owner/you path are never path tokens")
# an error inside the safety scan means HOLD on every path, never approve
import safety_scan  # noqa: E402
real = safety_scan.text_classes


def boom(*a, **k):
    raise RuntimeError("scan broke")


safety_scan.text_classes = boom
for path in PATHS:
    try:
        got = run(["pick a name"], path)
    except Exception as err:  # the old gate lets the error escape
        got = "raised: %s" % err
    check(got is False, "a raising safety scan holds on path %s (got %r)" % (path, got))
safety_scan.text_classes = real
check(run(["pick a name"], "on") is True, "negative control: with the scan restored a plain item is taken again")
sys.modules["safety_scan"] = None  # an import that fails holds too
for path in PATHS:
    try:
        got = run(["pick a name"], path)
    except Exception as err:
        got = "raised: %s" % err
    check(got is False, "a failing safety_scan import holds on path %s (got %r)" % (path, got))
sys.modules["safety_scan"] = safety_scan
check(run(["pick a name"], "on") is True, "negative control: with the import restored a plain item is taken again")
# the owner_gate helper: an import that fails, or a helper that raises, holds on every path, never approves
import importlib  # noqa: E402


def reload_dlf():
    importlib.reload(dlf)
    dlf.file_line = lambda *a, **k: ("L1", "ok")


sys.modules["owner_gate"] = None
reload_dlf()
for path in PATHS:
    try:
        got = run(["pick a name"], path)
    except Exception as err:
        got = "raised: %s" % err
    check(got is False, "a failing owner_gate import holds on path %s (got %r)" % (path, got))
del sys.modules["owner_gate"]
reload_dlf()
check(run(["pick a name"], "on") is True, "negative control: with owner_gate importable a plain item is taken again")
import owner_gate  # noqa: E402
real_named = owner_gate.safety_named
owner_gate.safety_named = boom
for path in PATHS:
    try:
        got = run(["pick a name"], path)
    except Exception as err:
        got = "raised: %s" % err
    check(got is False, "a raising owner_gate holds on path %s (got %r)" % (path, got))
owner_gate.safety_named = real_named
check(run(["pick a name"], "on") is True, "negative control: with owner_gate restored a plain item is taken again")
for name in ("owner_call", "past_act"):  # a failure in any moved helper holds too
    real_fn = getattr(owner_gate, name)
    setattr(owner_gate, name, boom)
    for path in PATHS:
        try:
            got = run(["pick a name"], path)
        except Exception as err:
            got = "raised: %s" % err
        check(got is False, "a raising owner_gate.%s holds on path %s (got %r)" % (name, path, got))
    setattr(owner_gate, name, real_fn)
    check(run(["pick a name"], "on") is True, "negative control: with owner_gate.%s restored a plain item is taken again" % name)
for name in ("owner_call", "safety_named"):  # a helper that returns something other than False holds too
    real_fn = getattr(owner_gate, name)
    for bad in (None, 0, "", []):
        setattr(owner_gate, name, lambda *a, _b=bad, **k: _b)
        for path in PATHS:
            check(run(["pick a name"], path) is False, "owner_gate.%s returning %r holds on path %s" % (name, bad, path))
    setattr(owner_gate, name, real_fn)
    check(run(["pick a name"], "on") is True, "negative control: with owner_gate.%s restored a plain item is taken again" % name)
# owner_call folds the same way safety_named does: a zero-width character or a lookalike letter cannot hide the owner
for text in ("ow​ner decides", "ownеr decides", "the пwner decides".replace("п", "о"), "usеr decides", "уou decide", "humаn call", "the owner decidеs", "ownеr​ decides"):
    for path in PATHS:
        check(run([text], path) is False, "the disguised owner text %s holds on path %s" % (ascii(text), path))
check(run(["pick a name"], "on") is True and run(["the owner approved this earlier"], "on") is True, "negative control: a plain item and a past act are still taken")
# any Unicode format character (category Cf) in the raw text holds, whatever it hides
for text in ("owner​decides", "pick​ a name", "pick a n­ame", "pick a name﻿", "pick ‮a name"):
    for path in PATHS:
        check(run([text], path) is False, "the raw text %s holds on path %s" % (ascii(text), path))
check(run(["pick a name"], "on") is True and run(["Edit docs/x.md"], "on") is True, "negative control: a text with no format character is still taken")
# after NFKC, a leftover combining mark (Mn) or a blank filler holds, in an owner-word text and in a safety-word text with no .loop
FORMS = ("️", "͏", "឴", "ㅤ", "ᅟ", "ᅠ", "⠀", "ﾠ")
for form in FORMS:
    for text in ("ow%sner decides" % form, "us%ser decides" % form, "de%slete the repo backup" % form, "spend mo%sney now" % form):
        for path in PATHS:
            check(run([text], path) is False, "the text %s holds on path %s" % (ascii(text), path))
for text in ("owner̀ decides", "us̀er decides", "del̀ete the repo backup", "spend m̀oney now"):  # a mark that NFKC cannot compose
    for path in PATHS:
        check(run([text], path) is False, "the text %s holds on path %s" % (ascii(text), path))
for text in ("café pick a name", "café pick a name", "pick a name"):
    check(run([text], "on") is True, "negative control: %s is still taken (NFKC composes an accent)" % ascii(text))
print("FAILED: %d" % len(failed) if failed else "ALL PASS")
sys.exit(1 if failed else 0)
