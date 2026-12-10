#!/usr/bin/env python3
"""No spec page leaves milestone sync for later in its Non-goals while DOC-17's rules stand (#4546; v110-spec-in-2).

DOC-17 moved to FEAT-3, FEAT-4 and PRIN-1 (spec_data.tsv). The three lines must be on the page spec_data.tsv gives their IDs, anchored on the ID and
status word, with their wording; every spec page has a `### Non-goals` section; no Non-goals line says syncing milestones is left for later.
Copies of the pages, each broken one way, prove the check fails. The old condition ('if DOC-17 mentions milestone') is gone: no spec requirement
syncs milestones, so the Non-goals rule is unconditional (task-end list).
usage: test-doc-nongoal-milestone.py [ROOT]   ROOT defaults to this repo
"""
import os
import re
import shutil
import sys
import tempfile

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WANT = [("FEAT-3", "New", "Every requirement has a permanent ID that's never reused or renumbered. Tests, issues and pull requests point at that ID."),
        ("FEAT-4", "Changed", "Only my approval makes a requirement or a test case Reviewed, given as a GitHub review. I'm the code owner of the spec pages with their test cases, the release briefs and the settings file, so a change to any of them merges only after I approve its latest commit. The loop is its own GitHub App and can't approve."),
        ("PRIN-1", "New", "There is one fixed list of principles, in a fixed order. Each has a number, a name, a short statement and one headline measure, and it's written, reviewed and revised by the same rules as a requirement.")]


def check(root):
    bad = []
    wiki = os.path.join(root, "docs", "wiki")
    rows = [l.split("\t") for l in open(os.path.join(root, "skills/workflow-docs/scripts/spec_data.tsv")).read().split("\n") if l.startswith("id\t")]
    page_of = {r[1]: r[2] for r in rows}
    for key, status, text in WANT:
        lines = open(os.path.join(wiki, page_of[key]), encoding="utf-8").read().split("\n") if key in page_of else []
        if "- **%s** (%s) %s" % (key, status, text) not in lines:
            bad.append("%s is not on its spec page with its wording and status" % key)
    for name in sorted(os.listdir(wiki)):
        if not re.match(r"spec-[A-Za-z]+\.md$", name):
            continue
        body = open(os.path.join(wiki, name), encoding="utf-8").read().replace("\r\n", "\n")
        non = re.search(r"^### Non-goals\n(.*?)(?=^### |\Z)", body, re.M | re.S)
        if not non:
            bad.append("%s has no Non-goals section" % name)
            continue
        for line in non.group(1).splitlines():
            if re.search(r"\bsyncing\b[^.]*\bmilestones?\b", line, re.I) and "later" in line.lower():
                bad.append("%s: a Non-goals line leaves milestone sync for later: %s" % (name, line[:100]))
    return bad


def broken(name, fn):
    tmp = tempfile.mkdtemp()
    shutil.copytree(os.path.join(ROOT, "docs", "wiki"), os.path.join(tmp, "docs", "wiki"))
    os.makedirs(os.path.join(tmp, "skills", "workflow-docs", "scripts"))
    shutil.copy(os.path.join(ROOT, "skills/workflow-docs/scripts/spec_data.tsv"), os.path.join(tmp, "skills/workflow-docs/scripts"))
    page = os.path.join(tmp, "docs", "wiki", name)
    text = open(page, encoding="utf-8").read()
    open(page, "w", encoding="utf-8").write(fn(text))
    try:
        return check(tmp)
    finally:
        shutil.rmtree(tmp)


bad = check(ROOT)
page_of = {l.split("\t")[1]: l.split("\t")[2] for l in open(os.path.join(ROOT, "skills/workflow-docs/scripts/spec_data.tsv")).read().split("\n") if l.startswith("id\t")}
for key, status, text in WANT:
    line = "- **%s** (%s) %s" % (key, status, text)
    for what, fn in (("no line", lambda t: t.replace(line + "\n", "")), ("wording changed", lambda t: t.replace(text, text + " Also.")),
                     ("no status word", lambda t: t.replace("- **%s** (%s) " % (key, status), "- **%s** " % key))):
        if broken(page_of[key], fn) != ["%s is not on its spec page with its wording and status" % key]:
            bad.append("negative control passed: %s, %s" % (key, what))
if not broken("spec-TEST.md", lambda t: t.replace("### Non-goals\n", "### Goals not\n")):
    bad.append("negative control passed: a spec page with no Non-goals section")
if not broken("spec-TEST.md", lambda t: re.sub(r"(### Non-goals\n)", r"\1- Syncing milestones: left for later goals.\n", t, count=1)):
    bad.append("negative control passed: an injected 'syncing milestones ... later' Non-goals line")
if bad:
    print("FAIL: " + "; ".join(bad))
    sys.exit(1)
print("PASS: FEAT-3, FEAT-4 and PRIN-1 carry DOC-17's rules on the spec pages, every spec page has Non-goals, and none leaves milestone sync for later (controls: no line, wording changed, no status word, no section, an injected line)")
