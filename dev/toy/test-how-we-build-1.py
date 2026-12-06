#!/usr/bin/env python3
# windows: ok
"""v120-how-we-build-1-2, done line 1: a goal that builds a tool must say what it searched and adopted (SEARCH_ADOPT_MISSING).
Every case prints PASS or FAIL and the run exits 0 only when all pass. On the old code (no searched_gap) each case prints FAIL, it does not crash.
The temporary repo ignores the user's and the system's git config (GIT_CONFIG_GLOBAL and GIT_CONFIG_NOSYSTEM), so a local setting can't change a result."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "workflow-delivery", "scripts"))
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


tmp = tempfile.mkdtemp(prefix="how-we-build-1-")
env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
           GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)


def git(*argv):
    return subprocess.run(["git"] + list(argv), cwd=tmp, capture_output=True, text=True, env=env)


class Goal:
    """What searched_gap asks of the goal module: config() and run()."""
    def config(self):
        return {"base": "main"}

    def run(self, argv):
        return subprocess.run(argv, cwd=tmp, capture_output=True, text=True, env=env)


git("init", "-q", "-b", "main")
os.makedirs(os.path.join(tmp, "skills", "workflow-delivery", "scripts"))
open(os.path.join(tmp, "skills", "workflow-delivery", "scripts", "old.py"), "w").write("x = 1\n")
git("add", "-A")
git("commit", "-qm", "base")
git("update-ref", "refs/remotes/origin/main", "main")

try:
    import fit_budget
    gap = getattr(fit_budget, "searched_gap", None)
except Exception:  # the old code: the check is missing, so every case below prints FAIL
    gap = None


def ask(searched, touches):
    return gap(Goal(), searched, touches) if gap else "(no searched_gap in the code)"


new = ["skills/workflow-delivery/scripts/new_tool.py", "dev/toy/test-new.py"]
text = ask("", new)
check(gap is not None and "SEARCH_ADOPT_MISSING" in text and "new_tool.py" in text, "a brief that adds a new script and has no Searched line is refused with SEARCH_ADOPT_MISSING: %r" % text[:90])
for empty in ("none", "x", "  N/A "):
    check(gap is not None and "SEARCH_ADOPT_MISSING" in ask(empty, new), "a Searched value of %r is refused as empty" % empty)
check(gap is not None and ask("searched PR-template checkers and review bots; adopted none, ours is one regex over one field", new) == "", "a brief with a Searched line passes")
check(gap is not None and ask("", ["dev/toy/test-only.py", "skills/workflow-delivery/scripts/old.py"]) == "", "a brief that builds no tool (a toy and an existing script) is not asked")
check(gap is not None and "SEARCH_ADOPT_MISSING" in ask("", [".github/workflows/new.yml"]), "a new workflow file is a tool")
git("update-ref", "-d", "refs/remotes/origin/main")
git("branch", "-m", "main", "other")
check(gap is not None and ask("", new) == "", "no base ref to compare with: the check is skipped (it prints a NOTE), it never refuses blind")
print("%s: done line 1: a goal that builds a tool names what it searched and adopted" % ("FAIL" if failed else "PASS"))
sys.exit(1 if failed else 0)
