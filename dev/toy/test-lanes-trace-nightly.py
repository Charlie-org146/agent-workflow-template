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
  rows     line 3 (C1636): only the lanes-trace lines of the limits, known, relevel and row tables are compared with the base (merge-base of origin/main), by exact id; each side must hold exactly one;
  control  the detectors catch what they should (whole ids, no vacuous selection, an unrecognized or doubled step).
A tool that fails is "tool failed rc=N" and exits 3: a crash never reads as the red."""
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
CASES = ("pr", "nightly", "rows", "control")
only = sys.argv[1] if len(sys.argv) > 1 else ""
if only and only not in CASES:
    sys.exit("usage: test-lanes-trace-nightly.py [%s]" % "|".join(CASES))
FAILS = []
RAN = []
NL, TAB = chr(10), chr(9)


def check(case, text, ok):
    RAN.append(case)
    print("%s: %s/%s" % ("PASS" if ok else "FAIL", case, text))
    if not ok:
        FAILS.append(case)


def want(case):
    return only in ("", case)


def lf(data):
    return data.replace(b"\r\n", b"\n")


def read(path):
    with open(path, "rb") as handle:
        return lf(handle.read()).decode("utf-8")


def tool(args, root, allow=()):
    """Run a command with cwd = the tree under test; any exit code but 0 (or those in allow) is 'tool failed rc=N', exit 3."""
    done = subprocess.run(args, cwd=root, capture_output=True, env=dict(os.environ, LOOP_ROLE="worker", PYTHONIOENCODING="utf-8"))
    if done.returncode and done.returncode not in allow:
        print("tool failed rc=%d: %s" % (done.returncode, lf(done.stderr).decode("utf-8", "replace").strip()[-300:]))
        sys.exit(3)
    return done.returncode, lf(done.stdout).decode("utf-8", "replace")


def step(text):
    """(kind, level-or-reason): ('ids', None), ('run', LEVEL) or ('bad', why), from the shard job's non-comment lines (trailing comments stripped)."""
    if "\n  shard:" not in text or "\n  affected:" not in text:
        return "bad", "unrecognized PR step: no shard job"
    job = text.split("\n  shard:")[1].split("\n  affected:")[0]
    lines = [re.sub(r"\s#\s.*$", "", x) for x in job.splitlines() if x.strip()[:1] != "#"]
    ids = [x for x in lines if "regression.py ids --but-skips" in x]
    levels = [m for x in lines for m in re.findall(r"regression\.py run (\S+)", x)]
    full = [x for x in lines if re.search(r"regression\.py run (?!--ids)\S+ --reuse --tier goal", x)]
    if len(ids) == 1 and not full and set(levels) <= {"--ids"}:
        return "ids", None
    if len(full) == 1 and not ids and len(set(levels)) == 1 and levels[0] != "--ids":
        return "run", levels[0]
    return "bad", "unrecognized PR step (%d ids lines, %d level lines)" % (len(ids), len(full))


def other_levels(text, level):
    """Every non-comment line of the whole workflow that runs regression.py at a level but this one (a second selector anywhere)."""
    lines = [re.sub(r"\s#\s.*$", "", x) for x in text.splitlines() if x.strip()[:1] != "#"]
    return [m for x in lines for m in re.findall(r"regression\.py run (\S+)", x) if m not in ("--ids", level)]


def selection(root, kind, level):
    """The set of row ids the step selects, worked out by the tool in root; exits 3 if the tool fails; None when the table is not armed here."""
    if kind == "ids":
        rc, out = tool([sys.executable, "-B", os.path.join(root, "skills", "workflow-regression", "scripts", "regression.py"), "ids", "--but-skips"], root)
        return {x for x in out.strip().splitlines()[-1].split(",")} if out.strip() else set()
    sys.path.insert(0, os.path.join(root, "skills", "workflow-delivery", "scripts"))
    try:
        import cover_claims
        base_plan = cover_claims.PLAN
    finally:
        sys.path.pop(0)
    assert 'pr = [k for k in planned("L1", None)[1][0] if k not in off]' in base_plan, "cover_claims.PLAN no longer holds the pr line this toy replaces"
    plan = base_plan.replace('pr = [k for k in planned("L1", None)[1][0] if k not in off]', 'pr = [r["id"] for r in planned("%s", None)[0]]' % level)
    assert level == "L1" or plan != base_plan
    rc, out = tool([sys.executable, "-B", "-c", plan, os.path.join(root, "skills", "workflow-regression", "scripts")], root)
    try:
        got = json.loads(out.strip().splitlines()[-1])["pr"]
    except (ValueError, KeyError, IndexError):
        print("tool failed rc=0: the plan printed no JSON line")
        sys.exit(3)
    return None if got is None else {x.strip() for x in got}


def verdict(got):
    """The red lines: None (unarmed), a tiny selection, or lanes-trace itself (a whole id) in it."""
    if got is None:
        return "unarmed: no PR selection to prove"
    if len(got) < 100 or "lanes-trace-check" not in got:
        return "selection too small to prove anything (%d rows)" % len(got)
    if "lanes-trace" in got:
        return "lanes-trace is in the selection"
    return ""


def case_pr():
    text = read(os.path.join(ROOT, ".github", "workflows", "regression-pr.yml"))
    kind, level = step(text)
    check("pr", "the PR step is recognized (%s %s)" % (kind, level), kind != "bad")
    if kind == "bad":
        print(level)
        return
    check("pr", "no other regression.py run level anywhere in the workflow", other_levels(text, level or "") == [])
    check("pr", "the matrix feeds shards 0-7 and the tree job", "shard: [0, 1, 2, 3, 4, 5, 6, 7, tree]" in text)
    if kind == "run":
        table = os.path.join(ROOT, ".loop", "regression-relevel.tsv")
        mine = [x.split(TAB) for x in read(table).split(NL) if x]
        row = next((y for y in mine if y[0] == "lanes-trace"), [])
        check("pr", "this tree's own relevel table holds lanes-trace at L2", row[1:3] == ["nightly", "L2"])
    got = selection(ROOT, kind, level)
    why = verdict(got)
    check("pr", "lanes-trace is not in a pull request's selection" + (": " + why if why else ""), not why)
    if why == "lanes-trace is in the selection":
        print("lanes-trace is in the selection")


def case_nightly():
    nightly = read(os.path.join(ROOT, ".github", "workflows", "regression.yml"))
    target = "REGRESSION_TARGET: ${{ inputs.target || (inputs.cleanup && 'nightly' || 'L2') }}"
    check("nightly", "the scheduled run's target line is the whole L2 / nightly default", any(x.strip() == target for x in nightly.splitlines()))
    got = selection(ROOT, "run", "L2")
    check("nightly", "the L2 selection still holds lanes-trace", got is not None and "lanes-trace" in got)
    sys.path.insert(0, REG)
    import completion
    sys.path.pop(0)
    check("nightly", "lanes-trace keeps its own 1800 s limit", completion.limit(ROOT, "lanes-trace", 200) == 1800)
    known = [x for x in read(os.path.join(ROOT, ".loop", "regression-known.tsv")).split(NL) if x.split(TAB)[0] == "lanes-trace"]
    check("nightly", "its known line is the pinned one", len(known) == 1 and hashlib.sha256(known[0].encode()).hexdigest() == KNOWN_SHA)


def base_text(path):
    """The base's text of path (merge-base of origin/main and HEAD), or None when there is no such base ref; a failing git show is 'tool failed'."""
    rc, out = tool(["git", "merge-base", "origin/main", "HEAD"], ROOT, allow=(1, 128))
    if rc or not out.strip():
        return None
    rc, text = tool(["git", "show", out.strip() + ":" + path], ROOT)
    return text


def lines_of(text):
    got = text.split(NL)
    return got[:-1] if got[-1:] == [""] else got


def lt_lines(text):
    """The lanes-trace lines of a table: the lines whose id is exactly lanes-trace (not the prefix: lanes-trace-check and lanes-trace-nightly are other rows)."""
    return [x for x in lines_of(text) if x.split(TAB)[0] == "lanes-trace"]


def lt_verdict(path, mine, base):
    """'' when the head's lanes-trace line is the base's, else why not: exactly one such line on each side (so nothing is compared with nothing), and the same text."""
    if len(mine) != 1 or len(base) != 1:
        return "lanes-trace needs exactly one line in %s on each side (head %d, base %d)" % (path, len(mine), len(base))
    return "" if mine == base else "lanes-trace line changed in %s: %s" % (path, mine[0])


def case_rows():
    """line 3 (C1636): only the lanes-trace rows, their exact text and level, are compared with the base; other table edits do not matter."""
    for path in (".loop/regression-limits.tsv", ".loop/regression-known.tsv", ".loop/regression-relevel.tsv", ".loop/regression.tsv"):
        base = base_text(path)
        if base is None:
            if os.environ.get("GITHUB_EVENT_NAME") in ("pull_request", "push", "merge_group"):
                check("rows", path + " has a base ref to compare with", False)
            else:
                print("SKIP: rows/%s (no base ref)" % path)
                RAN.append("rows")
            continue
        why = lt_verdict(path, lt_lines(read(os.path.join(ROOT, path))), lt_lines(base))
        check("rows", why or path + " keeps its lanes-trace line as the base has it", not why)


def case_control():
    big = {"lanes-trace-check"} | {"r%d" % n for n in range(120)}
    check("control", "whole ids: lanes-trace-check is not lanes-trace", verdict(big) == "")
    check("control", "a selection that holds lanes-trace is caught", verdict(big | {"lanes-trace"}) == "lanes-trace is in the selection")
    check("control", "an unarmed table (None) is red", verdict(None).startswith("unarmed"))
    check("control", "an empty selection is red", verdict(set()).startswith("selection too small"))
    check("control", "a selection without lanes-trace-check is red", verdict({"r%d" % n for n in range(120)}).startswith("selection too small"))
    good = "x" + NL + "  shard:" + NL + "          IDS=$(python3 x/regression.py ids --but-skips) || exit 1  # why" + NL + '          R="python3 x/regression.py run --ids $IDS"' + NL + "  affected:" + NL
    new = "x" + NL + "  shard:" + NL + '          R="python3 x/regression.py run L1 --reuse --tier goal"  # why' + NL + "  affected:" + NL
    check("control", "the old text is the ids branch", step(good) == ("ids", None))
    check("control", "the new text is the level branch with its own level", step(new) == ("run", "L1"))
    check("control", "a run at L2 reads as L2", step(new.replace("L1", "L2")) == ("run", "L2"))
    both = good.replace("  affected:", '          R2="python3 x/regression.py run L1 --reuse --tier goal"' + NL + "  affected:")
    check("control", "both forms are unrecognized", step(both)[0] == "bad")
    check("control", "neither form is unrecognized", step("x" + NL + "  shard:" + NL + "          echo hi" + NL + "  affected:" + NL)[0] == "bad")
    two = new.replace("  # why", NL + "          python3 x/regression.py run L2 --reuse --tier goal")
    check("control", "a second level in the step is unrecognized", step(two)[0] == "bad")
    check("control", "a second level anywhere in the workflow is found", other_levels(new + "  other:" + NL + "          python3 x/regression.py run L2" + NL, "L1") == ["L2"])
    same = [TAB.join(["lanes-trace", "land", "x"])]
    check("control", "an unchanged lanes-trace line passes", lt_verdict("t", same, list(same)) == "")
    check("control", "a changed lanes-trace line is caught", lt_verdict("t", [same[0] + "y"], same).startswith("lanes-trace line changed in t:"))
    check("control", "a missing lanes-trace line is caught, never compared with nothing", lt_verdict("t", [], []).startswith("lanes-trace needs exactly one line"))
    check("control", "a lanes-trace-nightly or lanes-trace-check line is not a lanes-trace line", lt_lines(NL.join(["lanes-trace-nightly" + TAB + "x", "lanes-trace-check" + TAB + "x", ""])) == [])


for name, fn in (("pr", case_pr), ("nightly", case_nightly), ("rows", case_rows), ("control", case_control)):
    if want(name):
        fn()
if not RAN:
    sys.exit("FAILED: no check ran")
print("ALL PASS" if not FAILS else "FAILED: %s" % ", ".join(sorted(set(FAILS))))
sys.exit(1 if FAILS else 0)
