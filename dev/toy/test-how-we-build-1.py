#!/usr/bin/env python3
# windows: ok
"""v120-how-we-build-1-2, done line 1: a goal that builds a tool must say what it searched and adopted (SEARCH_ADOPT_MISSING).
Every case prints PASS or FAIL and the run exits 0 only when all pass. On the old code (no searched_gap) each case prints FAIL, it does not crash.
The temporary repo ignores the user's and the system's git config (GIT_CONFIG_GLOBAL and GIT_CONFIG_NOSYSTEM), so a local setting can't change a result.
Every GIT_* variable of the caller is dropped first, so a hook or a worktree that exports GIT_DIR can't point the toy at the real repo.
The temporary directory is removed on exit, on a failure too."""
import atexit
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "workflow-delivery", "scripts"))
sys.path.insert(0, SCRIPTS)
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


top = tempfile.mkdtemp(prefix="how-we-build-1-")
atexit.register(shutil.rmtree, top, ignore_errors=True)  # runs on a normal end, sys.exit and an uncaught error
tmp = os.path.join(top, "repo")
os.makedirs(tmp)
env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
           GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, PYTHONDONTWRITEBYTECODE="1")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"  # the import of fit_budget below writes no .pyc into the repo either
for key in [k for k in os.environ if k.startswith("GIT_")]:
    del os.environ[key]


def git(*argv):
    done = subprocess.run(["git"] + list(argv), cwd=tmp, capture_output=True, text=True, env=env)
    done.returncode and check(False, "git %s failed (%d): %s" % (" ".join(argv), done.returncode, (done.stdout + done.stderr).strip()))
    return done


class Goal:
    """What searched_gap asks of the goal module: config() and run()."""
    def config(self):
        return {"base": "main"}

    def run(self, argv):
        return subprocess.run(argv, cwd=tmp, capture_output=True, text=True, env=env)


git("init", "-q", "-b", "main")
os.makedirs(os.path.join(tmp, "skills", "workflow-delivery", "scripts"))
open(os.path.join(tmp, "skills", "workflow-delivery", "scripts", "old.py"), "w").write("x = 1\n")
os.makedirs(os.path.join(tmp, ".loop"))
open(os.path.join(tmp, ".loop", "config.json"), "w").write(json.dumps({"base": "main"}))
git("add", "-A")
git("commit", "-qm", "base")
git("update-ref", "refs/remotes/origin/main", "main")
flow = os.path.join(top, "flow.json")  # the skill flow goal.py new wants, kept out of the user's home
open(flow, "w").write(json.dumps({"steps": {step: "x" for step in ("idea", "plan", "review", "qa", "ship")}}))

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

# the real command line: goal.py new with a new tool in --touches and no --searched is refused before any branch exists
home = os.path.join(top, "home")  # HOME and USERPROFILE point inside the temp dir, so the command line touches no real home state
os.makedirs(home)
cli = subprocess.run([sys.executable, os.path.join(SCRIPTS, "goal.py"), "new", "toy-new-tool", "--here", "--goal", "toy", "--done", "a done line",
                      "--touches", "skills/workflow-delivery/scripts/new_tool.py"],
                     cwd=tmp, capture_output=True, text=True, env=dict(env, LOOP_FLOW=flow, HOME=home, USERPROFILE=home))
check(cli.returncode != 0 and "SEARCH_ADOPT_MISSING" in cli.stdout + cli.stderr, "goal.py new on the command line refuses a new tool with no --searched (exit %d): %r" % (cli.returncode, (cli.stdout + cli.stderr).strip()[:90]))
check(git("branch", "--show-current").stdout.strip() == "main" and git("branch", "--list", "loop/toy-new-tool*").stdout.strip() == "", "the refused goal.py new made no branch")
# the same command line with --searched: if the flag were not wired into args, every real call would be refused and only this case would notice
cli_ok = subprocess.run([sys.executable, os.path.join(SCRIPTS, "goal.py"), "new", "toy-searched-tool", "--here", "--goal", "toy", "--done", "a done line",
                         "--touches", "skills/workflow-delivery/scripts/new_tool.py", "--searched", "searched X; adopted none"],
                        cwd=tmp, capture_output=True, text=True, env=dict(env, LOOP_FLOW=flow, HOME=home, USERPROFILE=home))
check("SEARCH_ADOPT_MISSING" not in cli_ok.stdout + cli_ok.stderr and "unrecognized arguments" not in cli_ok.stdout + cli_ok.stderr, "goal.py new on the command line with --searched is not refused with SEARCH_ADOPT_MISSING and the flag is recognized:%r" % (cli_ok.stdout + cli_ok.stderr).strip()[:90])
check(gap is not None and "SEARCH_ADOPT_MISSING" in ask("", ["scripts/new.py"]), "a new file directly under scripts/ is a tool")

git("update-ref", "-d", "refs/remotes/origin/main")
git("branch", "-m", "main", "other")
seen = io.StringIO()
with contextlib.redirect_stdout(seen):
    result = ask("", new)
check(gap is not None and result == "" and "NOTE: no base ref to compare with" in seen.getvalue(), "no base ref to compare with: the check is skipped and prints the NOTE line, it never refuses blind: %r" % seen.getvalue().strip()[:90])
print("%s: done line 1: a goal that builds a tool names what it searched and adopted" % ("FAIL" if failed else "PASS"))
sys.exit(1 if failed else 0)
