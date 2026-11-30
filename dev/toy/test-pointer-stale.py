#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-docs/scripts/docs.py skills/workflow-docs/scripts/spec.py
"""pointer-stale: docs.py check never names a pointer page (one spec.pointers lists) STALE, and still names the spec page it points to
STALE when its mapped paths have commits since the page. Builds a throwaway repo in its own HOME: pointer page Old (maps o.txt) and
spec page spec-GOAL (maps g.txt), then commits on both mapped paths. PASS lines print after their asserts."""
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
docs = os.path.join(root, "skills", "workflow-docs", "scripts", "docs.py")
sys.path.insert(0, os.path.dirname(docs))
import spec  # noqa: E402

home = tempfile.mkdtemp(prefix="pointer-stale-home-")
os.environ.update({"HOME": home, "USERPROFILE": home, "LOOP_ROLE": "worker"})
os.environ.pop("LOOP_FLOW", None)
fails = 0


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


repo = tempfile.mkdtemp(prefix="pointer-stale-")
git("init", "-q", "-b", "main")
write(".loop/config.json", "{}\n")
write(".loop/docs.tsv", "Old\to.txt\nspec-GOAL\tg.txt\n")
write("o.txt", "one\n")
write("g.txt", "one\n")
write("skills/workflow-docs/scripts/spec_data.tsv",
      "page\tspec-GOAL.md\t1\t0\nid\tGOAL-1\tspec-GOAL.md\nold\tOLD-1\tGOAL-1\tOld.md\noldpage\tOld.md\t-\n")
write("docs/wiki/Old.md", "# Old\n\n" + spec.SENT + "\n\n[spec-GOAL.md](spec-GOAL.md): Goals\n\n- OLD-1: moved to GOAL-1\n")
write("docs/wiki/spec-GOAL.md", "<!-- workflow-docs -->\n# spec-GOAL\nThis page is the spec page of the throwaway repo and holds its goal requirements today.\n")
commit("pages")
write("o.txt", "two\n")
write("g.txt", "two\n")
commit("both mapped paths change after the pages")


def stale():
    out = subprocess.run([sys.executable, docs, "check"], cwd=repo, capture_output=True, text=True)
    return [l for l in (out.stdout + out.stderr).splitlines() if l.startswith("STALE ")]


check("guard: spec.pointers lists Old, so line 1 can go red", "Old" in spec.pointers(repo))
check("guard: spec-GOAL is not a pointer page", "spec-GOAL" not in spec.pointers(repo))
lines = stale()
check("line 1: a pointer page with commits on its mapped path is not named STALE", not any(l.startswith("STALE Old") for l in lines))
check("line 2: the spec page with commits on its mapped path is still named STALE", any(l.startswith("STALE spec-GOAL") for l in lines))
sys.exit(1 if fails else 0)
