#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-release/scripts/wiki.py skills/workflow-release/scripts/release.py skills/workflow-docs/scripts/spec.py skills/workflow-docs/scripts/docs.py .loop/routines.tsv
"""merge-stale-wiki: the merge step's stale-wiki check (wiki.pending) drops the routines.tsv FORMAT lines for routines on pointer pages, as
docs.py check does (C1638), at the merge call site only: release.docs_trouble (the cut gate's and the reviewer's call) still reports them.
Builds a throwaway repo from a copy of this repo's tracked files (no tags, no network, a fake gh first on PATH, its own HOME) and asserts
ONLY on the routines.tsv lines. PASS lines print after their asserts; FAIL on a miss; "ALL PASS" last. Made-up names only."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
tmp = tempfile.mkdtemp(prefix="merge-stale-wiki-")
home = os.path.join(tmp, "home")
bindir = os.path.join(tmp, "bin")
repo = os.path.join(tmp, "repo")
for d in (home, bindir, repo):
    os.makedirs(d)
with open(os.path.join(bindir, "gh"), "w", newline="\n") as handle:
    handle.write("#!/bin/sh\nexit 1\n")
os.chmod(os.path.join(bindir, "gh"), 0o755)
system_path = os.environ.get("PATH", "")
minimal = {"PATH": bindir + os.pathsep + system_path, "HOME": home, "USERPROFILE": home, "LANG": "C", "LOOP_ROLE": "worker",
           "GIT_TERMINAL_PROMPT": "0", "GH_PROMPT_DISABLED": "1"}
if os.environ.get("SYSTEMROOT"):
    minimal["SYSTEMROOT"] = os.environ["SYSTEMROOT"]  # Windows needs it to start a process
os.environ.clear()  # an explicit, minimal environment: nothing from the caller reaches the fixture
os.environ.update(minimal)
fails = 0


def check(name, ok):
    global fails
    print(("PASS: " if ok else "FAIL: ") + name)
    fails += 0 if ok else 1


def git(*args, cwd=None):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"] + list(args),
                          cwd=cwd or repo, capture_output=True, text=True)


names = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True).stdout.split("\0")
for name in names:
    src = os.path.join(root, name)
    if name and os.path.isfile(src):
        dst = os.path.join(repo, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
for name in ("skills/workflow-release/scripts/wiki.py", "skills/workflow-release/scripts/release.py", "skills/workflow-docs/scripts/spec.py"):
    shutil.copy2(os.path.join(root, name), os.path.join(repo, name))  # the code under test, even when uncommitted
git("init", "-q", "-b", "main")
git("add", "-A")
git("commit", "-q", "-m", "fixture")
sys.path.insert(0, os.path.join(root, "skills", "workflow-release", "scripts"))
sys.path.insert(0, os.path.join(root, "skills", "workflow-docs", "scripts"))
import release  # noqa: E402
import wiki  # noqa: E402

docs = os.path.join(repo, "skills", "workflow-docs", "scripts", "docs.py")
release.DOCS = docs
ROUTINES = re.compile(r"^REWRITE routines\.tsv:\d+: FORMAT ")


def routine_lines(lines):
    return [l for l in lines if ROUTINES.match(l)]


raw = release.docs_trouble(repo, "HEAD", whole=True)
held = routine_lines(raw)
check("the fixture holds the two routines.tsv DOC-16 FORMAT lines before the fix" if len(held) == 2
      else "the fixture has no routines.tsv DOC-16 line (the case would pass vacuously)", len(held) == 2)
quiet = getattr(wiki, "quieted", lambda tree, lines: lines)  # main's wiki.py has none: the red case prints its own FAIL line
mine = quiet(repo, raw)
check("wiki.pending's quiet drops the routines.tsv lines for routines on pointer pages" if not routine_lines(mine)
      else "wiki.pending still reports a routines.tsv DOC-16 line for a pointer-page routine", not routine_lines(mine))
check("the other lines are kept as they were", [l for l in raw if l not in held] == mine)
git("update-ref", "refs/remotes/origin/main", "HEAD")  # this throwaway repo's own refs, never the shared repo's
cfg = wiki.read_config(repo)
os.chdir(repo)
got = wiki.pending(repo, cfg)  # a real call of the merge path's check, not only wiki.quieted
check("wiki.pending() itself reports no routines.tsv line for a routine on a pointer page" if not routine_lines(got)
      else "wiki.pending() itself still reports a routines.tsv DOC-16 line for a pointer-page routine", not routine_lines(got))
os.chdir(root)
again = routine_lines(release.docs_trouble(repo, "HEAD", whole=True))
check("release.docs_trouble (the cut gate's and the reviewer's call) still reports the two routines.tsv lines" if len(again) == 2
      else "release.docs_trouble no longer reports them (the cut gate would stop refusing)", len(again) == 2)
fake = ["REWRITE routines.tsv:2: FORMAT Runbook: DOC-16 a routine on a feature page (got 'made-up-round'). Fix: x"]
check("a routine not on a pointer page is still reported" if quiet(repo, fake) == fake
      else "a routine on a non-pointer page was quieted", quiet(repo, fake) == fake)
stale = ["REWRITE Delivery: STALE made-up page changed"]
check("a genuinely stale page still refuses after the fix" if quiet(repo, stale + held) == stale
      else "a stale page no longer refuses", quiet(repo, stale + held) == stale)
broken = os.path.join(repo, "skills", "workflow-docs", "scripts", "spec.py")
os.remove(broken)
check("a tree whose spec.py is missing keeps every line (fails closed)", quiet(repo, raw) == raw)
shutil.rmtree(tmp, ignore_errors=True)
print("ALL PASS" if not fails else "%d FAILED" % fails)
sys.exit(1 if fails else 0)
