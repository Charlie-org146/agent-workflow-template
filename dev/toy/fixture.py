#!/usr/bin/env python3
# windows: ok
"""The one shared fixture step for the toys that need an OLD feature-page shape (v110-spec-in-2): after task 2 no page of this
repo has that shape, and the docs tool's checks for it are proven on fixtures copied byte for byte from e2fa360a9
(dev/toy/fixtures/<Page>.md; `git show e2fa360a9:docs/wiki/<Page>.md | cmp - dev/toy/fixtures/<Page>.md` proves each).
place(root, page): copy the fixture over root/docs/wiki/<page>.md and drop that page's own `oldpage` row from root's
spec_data.tsv (and the `old` rows whose page is that page, matched on the page name: console C26), so the spec check does not
judge it a pointer page. root must be a scratch copy, never this repo. A missing fixture raises; it never
skips. usage: fixture.py ROOT NAME [NAME...]  |  fixture.py --old-repo ROOT"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.realpath(os.path.join(HERE, "..", ".."))
FIXTURES = os.path.join(HERE, "fixtures")
DATA = os.path.join("skills", "workflow-docs", "scripts", "spec_data.tsv")


def place(root, page):
    if os.path.realpath(root) == REPO:
        raise SystemExit("fixture.py: %s is this repo; a fixture goes into a scratch copy only" % root)
    src = os.path.join(FIXTURES, page + ".md")
    if not os.path.isfile(src):
        raise SystemExit("fixture.py: no fixture %s (a missing fixture fails, it never skips)" % src)
    shutil.copyfile(src, os.path.join(root, "docs", "wiki", page + ".md"))
    data = os.path.join(root, DATA)
    if os.path.exists(data):
        with open(data, newline="") as handle:
            rows = handle.read().split("\n")
        gone = lambda r: r.startswith("oldpage\t%s.md\t" % page) or (r.startswith("old\t") and r.split("\t")[3:4] == ["%s.md" % page])
        with open(data, "w", newline="") as handle:
            handle.write("\n".join(r for r in rows if not gone(r)))


OLD = "e2fa360a9"


def old_repo(root):
    """For a toy that needs a whole clean old-shape repo (console C34): replace root's docs/, .loop/ and README.md with the ones at
    commit e2fa360a9, read from this repo's own history by `git archive` (the tools in root stay HEAD's); drop the spec data;
    keep python bytecode out of the scratch's history. It FAILS, never skips, when that commit is missing. root: a scratch copy."""
    import subprocess
    if os.path.realpath(root) == REPO:
        raise SystemExit("fixture.py: %s is this repo; the old repo goes into a scratch copy only" % root)
    have = subprocess.run(["git", "-C", REPO, "cat-file", "-e", OLD + "^{commit}"], capture_output=True)
    if have.returncode:
        raise SystemExit("fixture.py: commit %s is not in this checkout's history; this toy reads its fixture from it. Fix: use a full-history checkout (git fetch --unshallow)" % OLD)
    for name in ("docs", ".loop"):
        shutil.rmtree(os.path.join(root, name), ignore_errors=True)
    for name in ("spec_data.tsv", "spec_drops.tsv"):
        path = os.path.join(root, "skills", "workflow-docs", "scripts", name)
        if os.path.exists(path):
            os.remove(path)
    tar = subprocess.run(["git", "-C", REPO, "archive", OLD, "docs", ".loop", "README.md"], capture_output=True, check=True)
    subprocess.run(["tar", "-C", root, "-xf", "-"], input=tar.stdout, check=True)


if __name__ == "__main__":
    if sys.argv[1] == "--old-repo":
        old_repo(sys.argv[2])
    else:
        for name in sys.argv[2:]:
            place(sys.argv[1], name)
