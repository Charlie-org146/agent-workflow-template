#!/usr/bin/env python3
# reads: skills/workflow-docs/scripts/sections.py skills/workflow-docs/scripts/pageformat.py skills/workflow-docs/scripts/render.py
# reads: README.md docs/wiki/Home.md docs/wiki/Principles.md .loop/regression.tsv .loop/regression-runs.tsv
# windows: ok
"""DEL-21 (o291, o293): a principle table's Follows cell is a tagged bullet list, Adoption is the adopted lines over all lines,
Confidence is the share of the requirement's tests passing on the latest run, and docs check refuses an untagged line.
Value: protects=the Adoption and Confidence columns are computed, never typed, and a Follows line always carries a tag;
fails_when=an old 'a; b: adapted' cell is not migrated, the score counts adapted or planned as adopted, a failing test does not
lower Confidence, or an untagged line passes docs check; why_new=adoption read one trailing tag so it was 0% and Confidence was blank;
seam=none; no_claim=how the pages read."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(TOP, "skills", "workflow-docs", "scripts"))
sys.dont_write_bytecode = True
import sections as s  # noqa: E402

fails = 0


def check(name, ok):
    global fails
    print(("PASS: " if ok else "FAIL: ") + name)
    fails += not ok


old = "[A](https://a.test); [B](https://b.test): adapted"
new = s.bullets(old)
check("an old cell with one trailing tag becomes one tagged bullet per source", new == "- [A](https://a.test): adapted<br>- [B](https://b.test): adapted")
check("an old own tag stays own, and a source's own tag is kept", s.bullets("[A](u): adopted; [B](v): own today") == "- [A](u): adopted<br>- [B](v): own")
check("a bullet cell is migrated to itself", s.bullets(new) == new)
check("Adoption is the adopted lines over all lines", s.adoption("- [A](u): adopted<br>- [B](v): adapted<br>- [C](w): planned") == 33 and s.adoption("- [A](u): adopted") == 100)
check("negative control: adapted and planned lines count 0, and no lines is not measured", s.adoption("- [A](u): adapted<br>- [B](v): planned") == 0 and s.adoption("") is None)
# cases.counts reads the spec pages of the working folder's checkout (C4845): a fixture checkout holds the three cases the rows name,
# each a script-checked before-merge case of its own requirement, and both value files copied from this repo
here, work = os.getcwd(), tempfile.mkdtemp()
os.makedirs(os.path.join(work, "docs", "wiki"))
os.makedirs(os.path.join(work, ".loop"))
for rel in (".loop/case-runs.tsv", ".loop/case-checkers.tsv"):
    shutil.copy(os.path.join(TOP, rel), os.path.join(work, rel))
cell = "**%s case %d** (fixture)<br>Given: a fixture<br>When: before merge<br>Then: a fixture result<br>Checked by: script"
page = "### Tests\n\n| ID | Test | Checked on |\n|---|---|---|\n" + "".join("| %s | %s | |\n" % (req, cell % (req, num)) for req, num in (("DEL-1", 1), ("DEL-1", 2), ("DEL-2", 1)))
open(os.path.join(work, "docs", "wiki", "spec-DEL.md"), "w", encoding="utf-8").write(page)
subprocess.run(["git", "init", "-q"], cwd=work, check=True)
os.chdir(work)
tests = [["t1", "land", "x", "DEL-1", "", "[DEL-1.c1] a"], ["t2", "land", "x", "DEL-1", "", "[DEL-1.c2] b"], ["t3", "land", "x", "DEL-2", "", "[DEL-2.c1] c"], ["t4", "land", "x", "OTHER"]]
runs = {"t1": "PASS", "t2": "FAIL", "t3": "PASS"}
row = "[DEL-1 Every change (absorbs DEL-2)](https://x.test/wiki/Delivery) ([DEL-1 flow](f.svg))"
check("Confidence is the passing share of the requirement's tests, absorbed IDs included", s.confidence(row, tests, runs) == "67% (2 of 3)")
check("negative control: a failing test lowers it, and no tests is not measured", s.confidence(row, tests, dict(runs, t1="FAIL")) == "33% (1 of 3)" and s.confidence("[ZZ-9 none](u)", tests, runs) == s.UNDATA)
table = "| Requirement | Summary | Follows | Feature | Adoption | Confidence |\n|---|---|---|---|---|---|\n| ROW | text | - [A](u): adopted<br>- [B](v): adapted | F | 0% |  |\n".replace("ROW", row)
done = s.tables(table, tests, runs)
check("tables computes Adoption and Confidence into the row and a score line under the table", "| 50% | 67% (2 of 3) |" in done and "Adoption: 50% " in done)
check("negative control: a typed Confidence is overwritten, and kept only when the check asks", "| 50% | 67% (2 of 3) |" in s.tables(table.replace("0% |  |", "0% | 99% (1 of 1) |"), tests, runs) and "99% (1 of 1)" in s.tables(table.replace("0% |  |", "0% | 99% (1 of 1) |"), tests, runs, True))

os.chdir(here)
shutil.rmtree(work, ignore_errors=True)

# docs check: a copy of this repo's front pages, one Follows line left untagged
import render  # noqa: E402

tmp = tempfile.mkdtemp()
try:
    for rel in ("README.md", ".loop/config.json", "skills/workflow-health/references/commands.md"):
        os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
        shutil.copy(os.path.join(TOP, rel), os.path.join(tmp, rel))
    shutil.copytree(os.path.join(TOP, "docs", "wiki"), os.path.join(tmp, "docs", "wiki"))
    names = sorted(x[:-3] for x in os.listdir(os.path.join(tmp, "docs", "wiki")) if x.endswith(".md") and not x.startswith(("How-to", "Home", "Principles", "Tests", "Roadmap")))
    found = lambda: [x for x in render.front(tmp, names) if "Follows" in x[2]]
    check("docs check accepts the tagged Follows lists of this repo's README", not found())
    readme = open(os.path.join(tmp, "README.md"), encoding="utf-8", newline="").read()
    bad = re.sub(r"(<br>- \[[^\]]*\]\([^)]*\)): (adopted|adapted)", r"\1", readme, 1)
    check("the untagged-line sample differs from the README", bad != readme)
    open(os.path.join(tmp, "README.md"), "w", encoding="utf-8", newline="").write(bad)
    check("negative control: docs check refuses a Follows line with no tag", len(found()) == 1)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("ALL PASS" if not fails else "%d FAILED" % fails)
sys.exit(1 if fails else 0)
