#!/bin/bash
# reads: docs/wiki/spec-HLTH.md docs/wiki/spec-FIND.md docs/wiki/spec-ADOPT.md skills/workflow-docs/scripts/spec_data.tsv
# reads: .loop/regression.tsv
# Test the milestone-freeform wording and rows: DOC-4, DOC-10, HLT-2, HLT-4, AUT-2, AUT-3 and SET-1 say a milestone is
# optional (Unreviewed after the owner's un-review, or later re-reviewed with the same text), none says an issue or a pull
# request must have one (DOC-10 keeps a standing "Backlog: <Feature>" milestone per feature; the v2 rewrite of HLT-4 left
# the defect-on-no-milestone rule to the hlt4-feature-milestones and backlog-defect-home rows), and every other milestone-freeform row has a seen-failing date. usage: test-milestone-wording.sh
set -u
here=$(cd "$(dirname "$0")/../.." && pwd)
. "$here/dev/toy/reap.sh"
cd "$here" || exit 1
fails=0
ok() { echo "PASS: $1"; }
bad() { echo "FAIL: $1"; fails=$((fails + 1)); }

echo "== the live requirement lines on the spec pages (v110-spec-in-2: the four pages are pointer pages now)"
# HLT-2, HLT-4 and SET-1 resolve through spec_data.tsv to HLTH-1, FIND-1 and ADOPT-1; each line must be on the page spec_data.tsv gives its ID,
# anchored on its ID and status word; every ID line on the spec pages carries an allowed status word; no spec page says an issue or a pull request
# must have a milestone. Copies of the pages, each broken one way, prove the check fails (no line, the wording changed, no status word, a phrase).
# The `Review:` page header and the dead DOC-4/DOC-10/AUT-2/AUT-3 'moved to' legs are gone (task-end list).
out=$(python3 - <<'PY'
import os, re, shutil, tempfile
WANT = [("HLTH-1", "New", "Health checks every rule, every principle and every page, and its report gives one verdict per principle. It is deterministic and read-only."),
        ("FIND-1", "New", "Each finding, failing test or unfixed goal finding is one GitHub issue with its evidence, on its feature's Backlog milestone, until it's settled."),
        ("ADOPT-1", "New", "Any repo adopts the template with one safe command, run through Copier. A second run changes nothing.")]
PHRASES = ("every open issue is on", "issue to milestone to feature", "every open issue on a milestone")
STATUS = re.compile(r"^- \*\*[^*]*\*\* \((?:New|Changed|Reviewed|Draft|Edited)(?:, [A-Za-z-]+)*\)")


def check(root):
    bad = []
    rows = [l.split("\t") for l in open(os.path.join(root, "skills/workflow-docs/scripts/spec_data.tsv")).read().split("\n") if l.startswith("id\t")]
    page_of = {r[1]: r[2] for r in rows}
    for key, status, text in WANT:
        page = page_of.get(key)
        lines = open(os.path.join(root, "docs/wiki", page)).read().split("\n") if page else []
        if "- **%s** (%s) %s" % (key, status, text) not in lines:
            bad.append("%s is not on its spec page with its wording and status" % key)
    for name in sorted(os.listdir(os.path.join(root, "docs/wiki"))):
        if not re.match(r"spec-[A-Za-z]+\.md$", name):
            continue
        body = open(os.path.join(root, "docs/wiki", name)).read()
        for line in body.split("\n"):
            if re.match(r"^- \*\*[A-Z]{2,5}-\d", line) and not STATUS.match(line):
                bad.append("%s: an ID line without an allowed status word: %s" % (name, line[:40]))
        for phrase in PHRASES:
            if phrase in body.lower():
                bad.append("%s says %r" % (name, phrase))
    return bad


def copy(tmp, edit):
    shutil.copytree("docs/wiki", os.path.join(tmp, "docs/wiki"))
    os.makedirs(os.path.join(tmp, "skills/workflow-docs/scripts"))
    shutil.copy("skills/workflow-docs/scripts/spec_data.tsv", os.path.join(tmp, "skills/workflow-docs/scripts"))
    edit(os.path.join(tmp, "docs/wiki"))
    return tmp


def edited(name, fn):
    def go(wiki):
        page = os.path.join(wiki, name)
        text = open(page).read()
        open(page, "w").write(fn(text))
    return go


bad = check(".")
page_of = {l.split("\t")[1]: l.split("\t")[2] for l in open("skills/workflow-docs/scripts/spec_data.tsv").read().split("\n") if l.startswith("id\t")}
for key, status, text in WANT:
    name = page_of[key]
    controls = {"no line": lambda t: t.replace("- **%s** (%s) %s\n" % (key, status, text), ""),
                "wording changed": lambda t: t.replace(text, text.replace("every", "any", 1) if "every" in text else text + " Also."),
                "no status word": lambda t: t.replace("- **%s** (%s) " % (key, status), "- **%s** " % key)}
    for what, fn in controls.items():
        with tempfile.TemporaryDirectory() as tmp:
            if not check(copy(tmp, edited(name, fn))):
                bad.append("negative control passed: %s, %s" % (key, what))
with tempfile.TemporaryDirectory() as tmp:
    name = page_of["HLTH-1"]
    if not check(copy(tmp, edited(name, lambda t: t + "\n- Every open issue is on a milestone.\n"))):
        bad.append("negative control passed: a forbidden phrase")
print("; ".join(bad) or "CLEAN")
PY
)
[ "$out" = CLEAN ] && ok "the three live lines (HLTH-1, FIND-1, ADOPT-1) carry their wording and status on the spec pages, and no spec page says an issue or a pull request must have a milestone" || bad "wording: $out"
[ "$fails" = 0 ] && echo "PASS milestone-freeform:milestone-wording-unreviewed"

echo "== every other milestone-freeform row was seen failing"
f0=$fails
out=$(python3 - <<'PY'
rows = [l.rstrip("\n").split("\t") for l in open(".loop/regression.tsv") if not l.startswith("#")]
want = ["no-milestone-issue-ok", "no-milestone-page-ok", "home-milestone-optional", "pr-no-milestone", "pr-no-milestone",
        "regression-issue-no-milestone", "digest-no-milestone", "setup-no-milestone-step",
        "milestone-v1-free-form", "milestone-wording-unreviewed"]
have = {r[0]: r for r in rows}
gone = [w for w in want if w not in have]
unseen = [w for w in want if w in have and not have[w][4].strip()]
msg = (["missing " + ", ".join(gone)] if gone else []) + (["no seen_red for " + ", ".join(unseen)] if unseen else [])
print("; ".join(msg) or "CLEAN")
PY
)
[ "$out" = CLEAN ] && ok "the ten other rows exist and each has a seen-failing date" || bad "rows: $out"
[ "$fails" = "$f0" ] && echo "PASS milestone-freeform:milestone-rows-seen-red"
[ "$fails" = 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }
