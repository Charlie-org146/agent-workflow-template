"""The cover's claim by the base workflow's text (QUICK-5, task 23): which rows a claim may name.

Imported by cover.py, which passes its own sh, ids_of, REG and CLAIMS in, so a toy that patches cover.sh still reaches every call. Printed
reasons are codes, never repo names or URLs. Standard library only."""
import hashlib
import json
import os
import re
import sys

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10), as in cover.py; the TAGS child below inherits it

TAGS = r"""
import json, subprocess, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import completion
def git(*args):
    got = subprocess.run(["git"] + list(args), capture_output=True, text=True, timeout=30)
    return got.returncode, got.stdout
broke = []
tags = completion.tagged(sys.argv[2], completion.reader(git, broke))
print(json.dumps({"tagged": sorted(tags), "broke": sorted(set(broke))}))
"""

PLAN = r"""
import json, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import regression, tiers, lanes, runs, levels_gate, completion
root = regression.top(); levels_gate.check_read(root); rows = regression.live_rows(root)
def planned(word, record=0, drop=()):
    class A: tier, target, kind, reuse = "goal", word, None, True
    picked = [r for r in tiers.kinds(regression.chosen(rows, tiers.target(root, A)), None) if r["level"] not in ("draft", "covered") and r["id"] not in drop]
    return picked, tiers.plan(root, picked, lanes.record_path(root) if record == 0 else record)
armed = completion.armed(root)
pr = None
if armed:  # what the pull request's `run L1 --reuse --tier goal` runs on a runner: no lane record, no off_pr row (cmd_run drops it on a shard)
    off = completion.off_pr(root)
    pr = [k for k in planned("L1", None)[1][0] if k not in off]
picked, (todo, reused, old, why) = planned("land", drop=completion.lane_left_out(root))  # the local goal lane's plan: it leaves out the rows nightly in regression-limits.tsv, as cmd_run does (a protected row stays)
bad = [k for k, v in ((old or {}).get("rows") or {}).items() if v.get("status") in ("FAIL", "SKIPPED", "LEFT") or v.get("flaky")]
bad += runs.unproven(root, picked, regression.SEEN)  # a row with no seen-failing date fails the lane wherever it runs
todo += [k for k in bad if k in {r["id"] for r in picked} and k not in todo]  # a cut, failed, skipped or flaky row runs here, never reused
print(json.dumps({"todo": todo, "bad": bad, "l0": sorted(levels_gate.l0_ids(root)), "pr": pr}))
"""


def mode_of(root, base, sh, claims):
    """What a pull request on the base's workflow text really runs: "reached" (the L1 rows the change reaches), "every" (every row but the
    skips rows), "none" (rows the cover cannot name) or "" when the text is unread or not a reviewed one. The base's text, not this tree's:
    GitHub runs the base's workflow."""
    rc, yml = sh(["git", "show", "origin/%s:.github/workflows/regression-pr.yml" % base], root)
    return "" if rc else claims.get(hashlib.sha1(yml.strip().replace("\r\n", "\n").encode()).hexdigest(), "")


def select(root, cfg, names, sh, ids_of, reg, claims):
    """(covered, local, code): QUICK-5, claimed by the base workflow's text (mode_of). The reached-row text runs only the L1 rows the change reaches
    (the PLAN's `pr`: tiers.plan with no lane record, less off_pr), so covered = those rows less the skips rows, the base's nightly rows and the rows the base's level record puts off L0 and L1; the every-row
    texts run every row but the skips rows (less the base's nightly rows); an old text claims nothing (OLD); a table that is not armed here claims nothing (UNARMED). local = the skips rows and the protected (security or private) base-nightly rows the change
    reaches (all of them when it is unmapped); the other base-nightly rows are left out of the goal lane (cmd_run) and proved by the nightly run. code when something is unknown (REACH, LIST). A row is never claimed unless the pull request runs it."""
    base = cfg.get("base", "main")
    mode = mode_of(root, base, sh, claims)
    if mode == "none":
        return [], [], "OLD"
    if mode not in ("reached", "every"):
        return [], [], "WF"
    rc, out = sh([sys.executable, "-B", os.path.join(reg, "lanes_cli.py"), "affected", "--root", root, "--"] + names, root)
    found = re.search(r"^AFFECTED \d+ of \d+ rows \((.*)\)", out, re.M)
    unmapped = bool(re.search(r"^(UNMAPPED|DELETED) ", out, re.M))
    if rc or not (found or unmapped):
        return [], [], "REACH"
    reach = (set(found.group(1).split(", ")) - {"none", ""}) if found else set()
    skips = set()
    for ref in ("origin/%s" % base, "HEAD"):  # GitHub reads the merge ref: a row on either the base's or this branch's list is not run there
        rc, out = sh(["git", "show", "%s:.loop/regression-skips.tsv" % ref], root)
        if rc and sh(["git", "ls-tree", "--full-tree", ref, "--", ".loop/regression-skips.tsv"], root) != (0, ""):
            return [], [], "LIST"  # the list is there (or unknown) but unread: no row may be claimed
        skips |= ids_of(out, 0)
    rc, out = sh(["git", "show", "origin/%s:.loop/regression-limits.tsv" % base], root)  # GitHub runs the merge ref: a row the base lists nightly may be off the pull request (a protected one runs there too); it also runs here, never claimed alone
    if rc and sh(["git", "ls-tree", "--full-tree", "origin/%s" % base, "--", ".loop/regression-limits.tsv"], root) != (0, ""):
        return [], [], "LIST"
    nightly = set() if rc else {c[0] for c in (x.split("\t") for x in out.splitlines() if x[:1] != "#") if len(c) == 3 and c[1] == "nightly"}
    rc, out = sh(["git", "show", "HEAD:.loop/regression.tsv"], root)
    if rc:
        return [], [], "LIST"
    rows = [x.split("\t") for x in out.splitlines() if x.strip() and x[0] != "#"]
    everything = {r[0] for r in rows if r[1:2] and r[1] not in ("draft", "covered")}
    held = skips | nightly  # the rows the pull request does not run
    rc, out = sh([sys.executable, "-B", "-c", TAGS, reg, base], root)  # the one set of protected rows the goal lane also reads, in the regression skill's own process (no cross-skill import here)
    try:
        got = json.loads(out.splitlines()[-1])
        tagged, broke = set(got["tagged"]), got["broke"]
    except (ValueError, KeyError, IndexError):
        return [], [], "REACH"
    if rc:
        return [], [], "REACH"
    if broke:
        return [], [], "LIST"  # a level record that is there could not be read (the lane keeps every nightly row then): no row may be claimed
    ran = skips | (nightly & tagged)  # what the lane runs of them: the skips rows and a protected nightly row; the other nightly rows are left out of the lane and proved by the nightly run
    local = sorted(ran & everything if unmapped else ran & reach)
    if mode == "every":
        return sorted(everything - held), local, ""
    rc, out = sh([sys.executable, "-B", "-c", PLAN, reg], root)
    if rc or not out:
        return [], [], "REACH"  # the plan could not be worked out: never read as an unarmed table
    try:
        pr = json.loads(out.splitlines()[-1])["pr"]
    except (ValueError, KeyError, IndexError):
        return [], [], "REACH"
    if pr is None:
        return [], [], "UNARMED"  # the table is not armed on this branch: the base's `run L1` line and this table disagree
    rc, record = sh(["git", "show", "origin/%s:.loop/regression-relevel.tsv" % base], root)  # GitHub runs the merge ref: a row the base moved off L0 and L1 is not run there
    if rc and sh(["git", "ls-tree", "--full-tree", "origin/%s" % base, "--", ".loop/regression-relevel.tsv"], root) != (0, ""):
        return [], [], "LIST"  # the record is there (or unknown) but unread: no row may be claimed
    moved = set() if rc else {r[0] for r in (x.split("\t") for x in record.splitlines() if x and x[0] != "#") if len(r) > 2 and r[2] not in ("L0", "L1")}
    return sorted(set(pr) & everything - held - moved), local, ""
