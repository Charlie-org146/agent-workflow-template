#!/usr/bin/env python3
# windows: ok
# reads: .github/workflows/regression-pr.yml .github/workflows/regression.yml skills/workflow-regression/scripts/regression.py skills/workflow-regression/scripts/tiers.py
# reads: skills/workflow-regression/scripts/completion.py skills/workflow-delivery/scripts/cover_claims.py .loop/regression-relevel.tsv .loop/regression-limits.tsv
# reads: .loop/regression-known.tsv .loop/regression.tsv
"""v110-lanes-trace-nightly: lanes-trace runs nightly only, never on a pull request (owner C724; #6002's level rule already meets it, this is the proof).
Cases (usage: test-lanes-trace-nightly.py [pr|nightly|rows|control]):
  pr       line 1: what a pull request selects, worked out with the tool's own commands from the committed regression-pr.yml's own run line, does not
           hold lanes-trace (whole ids), on the shard step that feeds all 8 shards and the tree job; the old text (ids --but-skips) holds it: that is the red;
  nightly  line 2: the nightly (L2) selection still holds lanes-trace, its limit is still 1800 and its known line is the pinned one;
  rows     line 3: the limits, known, relevel and row tables are the base's text (merge-base of origin/main) except the one new line of this goal;
  control  the detectors catch what they should (whole ids, no vacuous selection, an unrecognized or doubled step)."""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = os.path.join(ROOT, "skills", "workflow-regression", "scripts")
KNOWN_SHA = "7e8413de5d87d0b23b036698c7275491a86b76a983d2fd7bd0e173a527fe4995"
NEW = "lanes-trace-nightly"
only = sys.argv[1] if len(sys.argv) > 1 else ""
FAILS = []


def check(case, text, ok):
    print("%s: %s/%s" % ("PASS" if ok else "FAIL", case, text))
    if not ok:
        FAILS.append(case)


def want(case):
    return only in ("", case)


def run(args, root=ROOT):
    done = subprocess.run([sys.executable, "-B"] + args, cwd=root, capture_output=True, text=True, env=dict(os.environ, LOOP_ROLE="worker"))
    return done.returncode, done.stdout.replace("\r\n", "\n"), done.stderr


def lf(data):
    return data.replace(b"\r\n", b"\n")


def read(path):
    with open(path, "rb") as handle:
        return lf(handle.read()).decode("utf-8")


def step(text):
    """('ids', None) or ('run', LEVEL) from the shard job's run lines, comments stripped; ('bad', why) on zero, two or a stray level."""
    job = text.split("\n  shard:")[1].split("\n  affected:")[0] if "\n  shard:" in text and "\n  affected:" in text else ""
    lines = [re.sub(r"\s#\s.*$", "", x) for x in job.splitlines() if x.strip()[:1] != "#"]
    ids = [x for x in lines if "regression.py ids --but-skips" in x]
    lev = [m for x in lines for m in re.findall(r"regression\.py run (\S+)", x)]
    full = [x for x in lines if re.search(r"regression\.py run (?!--ids)\S+ --reuse --tier goal", x)]
    if len(ids) == 1 and not full and set(lev) <= {"--ids"}:
        return "ids", None
    if len(full) == 1 and not ids and len(set(lev)) == 1 and lev[0] != "--ids":
        return "run", lev[0]
    return "bad", "unrecognized PR step"


def selection(root, kind, level):
    """The set of row ids the step selects, or None (unarmed or unreadable), worked out by the tool in root."""
    if kind == "ids":
        rc, out, err = run([os.path.join(root, "skills", "workflow-regression", "scripts", "regression.py"), "ids", "--but-skips"], root)
        return set(out.strip().splitlines()[-1].split(",")) if rc == 0 and out.strip() else None
    sys.path.insert(0, os.path.join(root, "skills", "workflow-delivery", "scripts"))
    try:
        import cover_claims
        plan = cover_claims.PLAN.replace('planned("L1", None)', 'planned("%s", None)' % level)
    finally:
        sys.path.pop(0)
    rc, out, err = run(["-c", plan, os.path.join(root, "skills", "workflow-regression", "scripts")], root)
    try:
        got = json.loads(out.strip().splitlines()[-1])["pr"]
    except (ValueError, KeyError, IndexError):
        return None
    return None if got is None else {x.strip() for x in got}


def verdict(kind, got):
    """The red lines: None, an empty or tiny selection, or lanes-trace itself in it (whole ids)."""
    if got is None:
        return "unarmed: no PR selection to prove"
    if kind == "run" and (len(got) < 100 or "lanes-trace-check" not in got):
        return "selection too small to prove anything (%d rows)" % len(got)
    if "lanes-trace" in got:
        return "lanes-trace is in the selection"
    return ""


def case_pr():
    text = read(os.path.join(ROOT, ".github", "workflows", "regression-pr.yml"))
    kind, level = step(text)
    check("pr", "the PR step is recognized (%s %s)" % (kind, level), kind != "bad")
    if kind == "bad":
        return
    check("pr", "the matrix feeds shards 0-7 and the tree job", "shard: [0, 1, 2, 3, 4, 5, 6, 7, tree]" in text)
    got = selection(ROOT, kind, level)
    why = verdict(kind, got)
    print("%s: pr/lanes-trace is not in a pull request's selection%s" % ("PASS" if not why else "FAIL", ": " + why if why else ""))
    if why:
        FAILS.append("pr")
        if kind == "ids" or why.startswith("lanes-trace"):
            print("lanes-trace is in the selection")


def case_nightly():
    nightly = read(os.path.join(ROOT, ".github", "workflows", "regression.yml"))
    check("nightly", "the scheduled run's default target is L2 (or nightly)", "'nightly' || 'L2'" in nightly)
    got = selection(ROOT, "run", "L2")
    check("nightly", "the L2 selection still holds lanes-trace", got is not None and "lanes-trace" in got)
    sys.path.insert(0, REG)
    import completion
    sys.path.pop(0)
    check("nightly", "lanes-trace keeps its own 1800 s limit", completion.limit(ROOT, "lanes-trace", 200) == 1800)
    known = [x for x in read(os.path.join(ROOT, ".loop", "regression-known.tsv")).split("\n") if x.split("\t")[0] == "lanes-trace"]
    check("nightly", "its known line is the pinned one", len(known) == 1 and hashlib.sha256(known[0].encode()).hexdigest() == KNOWN_SHA)


def base_text(path):
    rc, out, err = run(["-c", "import subprocess,sys;b=subprocess.run(['git','merge-base','origin/main','HEAD'],capture_output=True,text=True);"
                              "sys.exit(1) if b.returncode else print(subprocess.run(['git','show',b.stdout.strip()+':'+sys.argv[1]],capture_output=True).stdout.decode())", path])
    return out if rc == 0 and out.strip() else None


def case_rows():
    for path, drop in ((".loop/regression-limits.tsv", ""), (".loop/regression-known.tsv", ""), (".loop/regression-relevel.tsv", NEW), (".loop/regression.tsv", NEW)):
        base = base_text(path)
        if base is None:
            if os.environ.get("GITHUB_EVENT_NAME") in ("pull_request", "push"):
                check("rows", path + " has a base ref to compare with", False)
            else:
                print("SKIP: rows/%s (no base ref)" % path)
            continue
        mine = [x for x in read(os.path.join(ROOT, path)).split(chr(10)) if x]
        gone = [x for x in mine if drop and x.split(chr(9))[0] == drop]
        rest = [x for x in mine if x not in gone]
        ok = len(gone) <= 1 and rest == [x for x in base.split(chr(10)) if x]
        check("rows", path + " is the base's text" + (" plus exactly the one new line" if drop else ""), ok)


def case_control():
    check("control", "whole ids: lanes-trace-check is not lanes-trace", verdict("run", {"lanes-trace-check"} | {"r%d" % n for n in range(120)}) == "")
    check("control", "a selection that holds lanes-trace is caught", verdict("ids", {"lanes-trace"}) == "lanes-trace is in the selection")
    check("control", "an unarmed table (None) is red", verdict("run", None).startswith("unarmed"))
    check("control", "an empty selection is red", verdict("run", set()).startswith("selection too small"))
    good = 'x\n  shard:\n          IDS=$(python3 x/regression.py ids --but-skips) || exit 1  # why\n          R="python3 x/regression.py run --ids $IDS"\n  affected:\n'
    new = 'x\n  shard:\n          R="python3 x/regression.py run L1 --reuse --tier goal"  # why\n  affected:\n'
    check("control", "the old text is the ids branch", step(good) == ("ids", None))
    check("control", "the new text is the level branch with its own level", step(new) == ("run", "L1"))
    check("control", "a run at L2 reads as L2", step(new.replace("L1", "L2")) == ("run", "L2"))
    check("control", "both forms are unrecognized", step(good.replace("  affected:", "          R2=python3 x/regression.py run L1 --reuse --tier goal\n  affected:"))[0] == "bad")
    check("control", "neither form is unrecognized", step("x\n  shard:\n          echo hi\n  affected:\n")[0] == "bad")
    check("control", "a second level in the step is unrecognized", step(new.replace("  # why", "\n          python3 x/regression.py run L2 --reuse --tier goal")) [0] == "bad")


for name, fn in (("pr", case_pr), ("nightly", case_nightly), ("rows", case_rows), ("control", case_control)):
    if want(name):
        fn()
print("ALL PASS" if not FAILS else "FAILED: %s" % ", ".join(sorted(set(FAILS))))
sys.exit(1 if FAILS else 0)
