#!/usr/bin/env python3
# reads: skills/workflow-regression/scripts/regression.py skills/workflow-regression/scripts/runs.py skills/workflow-regression/scripts/completion.py skills/workflow-regression/scripts/lanes.py skills/workflow-regression/scripts/actions.py dev/toy/test-codex.sh dev/toy/codexrun.py dev/toy/reap.sh dev/toy/hist.py
"""skip-list-not-started (C1975, C2491): no runner starts a skip-list row unless its caller names it, and test-codex.sh's live part calls
a real codex only when asked to.

Two cases (argument: skip-list or codex-live; no argument runs both). Each builds its own toy repo or stand-in in a temp folder and runs the
child with an environment built from scratch (the stand-in folder first on PATH, a temp HOME, nothing else), so no CODEX_BIN, CODEX_HOME,
CODEX_LIVE, KEEP, LOOP_* or REGRESSION_RUN_SKIPPED leaks in. The marker files live outside the toy repo. Nothing here sets CODEX_LIVE and a
real codex is never on the child's PATH.

  skip-list    a toy repo whose skip list names a land row that writes a marker file: `regression.py run land` without REGRESSION_RUN_SKIPPED
               leaves the marker absent and prints `SKIPPED <id> (skip list)`; with the id named in REGRESSION_RUN_SKIPPED the marker is present;
  codex-live   a stand-in `codex` first on PATH that writes a marker when called (and fails `login status`): `test-codex.sh live` with CODEX_LIVE
               unset leaves the marker absent, exits 77 and prints the skip line "SKIPPED: live: not asked for (CODEX_LIVE=1 runs it)".
The last line is ALL PASS, and the exit status 0, only when every check of the cases run passed."""
import os
import shutil
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
REG = os.path.join(root, "skills", "workflow-regression", "scripts", "regression.py")
CODEX_TOY = os.path.join(root, "dev", "toy", "test-codex.sh")
failed = []
which = sys.argv[1] if len(sys.argv) > 1 else None
if which not in (None, "skip-list", "codex-live"):
    sys.exit("test-skip-list-not-started.py: no case '%s'; usage: [skip-list|codex-live]" % which)


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def scratch_env(home, front, extra=None):
    """The child's whole environment: the folder in front, python's folder, the system path, a temp HOME, a git identity."""
    path = os.pathsep.join([p for p in (front, os.path.dirname(sys.executable), "/usr/bin", "/bin") if p])
    env = {"PATH": path, "HOME": home, "USERPROFILE": home, "TMPDIR": home, "PYTHONDONTWRITEBYTECODE": "1", "LC_ALL": "C",
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.test", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.test"}
    env.update(extra or {})
    return env


def git(cwd, env, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env=env).stdout


def case_skip_list():
    base = tempfile.mkdtemp(prefix="sls-")
    try:
        home, marker, here = os.path.join(base, "home"), os.path.join(base, "marker"), os.path.join(base, "repo")
        os.makedirs(home)
        os.makedirs(os.path.join(here, ".loop"))
        env = scratch_env(home, "")
        git(here, env, "init", "-q", "-b", "main")
        git(here, env, "config", "commit.gpgsign", "false")
        with open(os.path.join(here, ".loop", "regression.tsv"), "w") as handle:
            handle.write("# id\tlevel\tcommand\tgoal\tseen_red\tdescription\tcategory\tlink\n")
            handle.write("sls-row\tland\ttouch %s\t\t2026-01-01\tx\tcriterion\t\n" % marker)
        with open(os.path.join(here, ".loop", "regression-skips.tsv"), "w") as handle:
            handle.write("# id\treason\nsls-row\tmachine only\n")
        git(here, env, "add", "-A")
        git(here, env, "commit", "-qm", "rows")

        def run(extra):
            return subprocess.run([sys.executable, REG, "run", "land", "--timeout", "30"], cwd=here, capture_output=True, text=True,
                                  env=scratch_env(home, "", extra), timeout=300)
        out = run(None)
        said = out.stdout + out.stderr
        check(not os.path.exists(marker), "a skip-list row is not started when REGRESSION_RUN_SKIPPED is unset (marker absent)")
        check("SKIPPED sls-row (skip list)" in said, "the held row is reported `SKIPPED sls-row (skip list)`: %r" % said[-300:])
        out = run({"REGRESSION_RUN_SKIPPED": "sls-row"})
        check(os.path.exists(marker), "with the id named in REGRESSION_RUN_SKIPPED the row starts (marker present): %r" % (out.stdout + out.stderr)[-300:])
    finally:
        shutil.rmtree(base, ignore_errors=True)


def case_codex_live():
    base = tempfile.mkdtemp(prefix="sls-codex-")
    try:
        home, front, marker = os.path.join(base, "home"), os.path.join(base, "bin"), os.path.join(base, "marker")
        os.makedirs(home)
        os.makedirs(front)
        standin = os.path.join(front, "codex")
        with open(standin, "w") as handle:  # writes a marker when called and fails `login status`, so a start ends at CODEX-E02 and never reaches exec
            handle.write("#!/bin/sh\ntouch '%s'\nexit 3\n" % marker)
        os.chmod(standin, 0o755)
        done = subprocess.run(["bash", CODEX_TOY, "live"], cwd=root, capture_output=True, text=True, env=scratch_env(home, front), timeout=600)
        said = done.stdout + done.stderr
        check(not os.path.exists(marker), "test-codex.sh live with CODEX_LIVE unset calls no codex binary (marker absent)")
        check(done.returncode == 77, "the toy exits 77 (SKIPPED) when the live part was not asked for: exit %d" % done.returncode)
        check("SKIPPED: live: not asked for (CODEX_LIVE=1 runs it)" in said, "the skip line is printed: %r" % said[-300:])
    finally:
        shutil.rmtree(base, ignore_errors=True)


if which in (None, "skip-list"):
    case_skip_list()
if which in (None, "codex-live"):
    case_codex_live()
if failed:
    print("%d FAILED" % len(failed))
    sys.exit(1)
print("ALL PASS")
