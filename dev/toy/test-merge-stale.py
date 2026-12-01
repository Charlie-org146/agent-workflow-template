#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-docs/scripts/docs.py
"""merge-stale: docs.py check judges a page edit that is identical on both sides of a merge (GitHub's merge view) by every commit
that edited the page, so the branch's own page edit still counts, and a real code change after the page is still named STALE.
Builds a throwaway repo in its own HOME. PASS lines print after their asserts."""
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
docs = os.path.join(root, "skills", "workflow-docs", "scripts", "docs.py")
home = tempfile.mkdtemp(prefix="merge-stale-home-")
os.environ.update({"HOME": home, "USERPROFILE": home, "LOOP_ROLE": "worker"})
os.environ.pop("LOOP_FLOW", None)
fails = 0
PAGE = "<!-- workflow-docs -->\n# Pg\nThis page describes the mapped code of the throwaway repo in enough plain words to count as written.\n%s\n"


def check(name, ok):
    global fails
    print(("PASS: " if ok else "FAIL: ") + name)
    fails += 0 if ok else 1


def git(*args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"] + list(args),
                          cwd=repo, capture_output=True, text=True)


def write(path, text):
    full = os.path.join(repo, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", newline="\n") as handle:
        handle.write(text)


def commit(message):
    git("add", "-A")
    git("commit", "-q", "-m", message)


def stale():
    out = subprocess.run([sys.executable, docs, "check"], cwd=repo, capture_output=True, text=True)
    return [x for x in (out.stdout + out.stderr).splitlines() if x.startswith("STALE ")]


repo = tempfile.mkdtemp(prefix="merge-stale-")
git("init", "-q", "-b", "main")
write(".loop/config.json", "{}\n")
write(".loop/docs.tsv", "Pg\tp.txt\n")
write("p.txt", "one\n")
write("docs/wiki/Pg.md", PAGE % "v1")
commit("page v1")
git("checkout", "-q", "-b", "feature")
write("p.txt", "two\n")
commit("code change on the branch")
write("docs/wiki/Pg.md", PAGE % "v2")
commit("branch re-renders the page")
git("checkout", "-q", "main")
write("docs/wiki/Pg.md", PAGE % "v2")
commit("main re-renders the page the same way")
git("merge", "-q", "--no-ff", "-m", "merge the branch", "feature")
check("guard: the page is identical on both sides of the merge", git("diff", "--stat", "main^1", "main^2", "--", "docs/wiki/Pg.md").stdout.strip() == "")
check("line 1: a page edit identical on both sides of a merge is not named STALE", not stale())
write("p.txt", "three\n")
commit("a real code change after the page")
check("line 2: a real code change after the merge is still named STALE", any(x.startswith("STALE Pg") for x in stale()))

# TD3318 (a): no loosening. A page whose mapped code changed with no page edit after it is STALE, on a plain branch and after a main merge.
repo = tempfile.mkdtemp(prefix="merge-stale-a-")
git("init", "-q", "-b", "main")
write(".loop/config.json", "{}\n")
write(".loop/docs.tsv", "Pg\tp.txt\n")
write("p.txt", "one\n")
write("docs/wiki/Pg.md", PAGE % "v1")
commit("page v1")
git("checkout", "-q", "-b", "feature")
write("p.txt", "two\n")
commit("code change, no page edit")
check("line 3: a page whose mapped code changed with no page edit is STALE on a plain branch", any(x.startswith("STALE Pg") for x in stale()))
git("checkout", "-q", "main")
write("other.txt", "x\n")
commit("main changes something unrelated")
git("merge", "-q", "--no-ff", "-m", "merge the branch", "feature")
check("line 4: the same page is STALE after a main merge", any(x.startswith("STALE Pg") for x in stale()))
sys.exit(1 if fails else 0)
