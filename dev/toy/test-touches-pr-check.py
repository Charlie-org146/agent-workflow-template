#!/usr/bin/env python3
"""Toy for v120-touches-pr-check: `goal.py pr` refuses TOUCHES_UNCOMMITTED while the head it would push lacks a recorded touch.

Each case builds its own repo and bare remote in a temporary folder. The helpers that need a network, a lane or a review
are stubbed; the goal's record, the touches commit, the refusals, the finding push and the branch push are the real ones.
"""
import argparse
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

for _key in [k for k in os.environ if k.startswith("GIT_")]:
    del os.environ[_key]
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", LOOP_ROLE="worker")
TEMP_HOME = tempfile.mkdtemp(prefix="toy-touches-home-")
os.environ.update(HOME=TEMP_HOME, USERPROFILE=TEMP_HOME, XDG_CONFIG_HOME=TEMP_HOME, LOOP_PRIVATE_NAMES=os.devnull)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "workflow-delivery", "scripts"))
import goal  # noqa: E402
import goal_steps  # noqa: E402

SLUG = "toy-touches"
GOAL = ".loop/goals/%s.md" % SLUG
SUBJECT = "Goal: %s touches" % SLUG
CODE = "TOUCHES_UNCOMMITTED"
HOOK_WORD = "HOOK-OUTPUT-7f3a"
REAL_PODS, REAL_RUN = goal.pods, goal.run
BOXES = []


def goal_text(line, done="Given a toy, when it runs, then it passes."):
    touches = "" if line is None else "- Touches: %s\n" % line
    return "# Toy\n\n- Slug: %s\n%s\n## Done lines\n\n1. %s\n" % (SLUG, touches, done)


class Box:
    """One case's repo, bare remote and run record, plus what its stubs should do."""

    def __init__(self, line="a.py", touches=("a.py",), checks=True, **over):
        self.top = tempfile.mkdtemp(prefix="toy-touches-")
        BOXES.append(self)
        self.repo, self.remote, self.hooks = (os.path.join(self.top, n) for n in ("repo", "remote.git", "hooks"))
        self.sync, self.lane = ("current", ""), ("pass", "LANE ok", [])
        self.during_lane = self.during_bump = None
        self.ahead, self.real_moved, self.regens = False, False, 0
        self.out, self.code = "", None
        os.mkdir(self.hooks)
        os.chdir(self.top)
        self.git("init", "-q", "--bare", self.remote)
        self.git("init", "-q", self.repo)
        os.chdir(self.repo)
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        for key, value in (("user.name", "toy"), ("user.email", "toy@example.invalid"), ("core.autocrlf", "false"),
                           ("commit.gpgsign", "false"), ("core.hooksPath", self.hooks.replace(os.sep, "/"))):
            self.git("config", key, value)
        self.put(".loop/config.json", json.dumps({"base": "main", "max_tries": 3}))
        self.commit("base", ".loop/config.json")
        self.git("remote", "add", "origin", self.remote)
        self.git("push", "-q", "origin", "main")
        self.main = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "-b", "loop/" + SLUG)
        self.put(GOAL, goal_text(line))
        self.commit("goal", GOAL)
        read = self.git("rev-parse", "HEAD")
        goal.SEEN.clear()
        state = {"slug": SLUG, "goal": "toy", "status": "running", "step": "checks", "tries": 0,
                 "branch": "loop/" + SLUG, "touches": list(touches), "log": [],
                 "flow": {step: "done" for step in goal.FLOW}, "done_sha": goal.done_sha(goal.done_lines(SLUG)),
                 "reads_from": "2026-01-01T00:00:00Z", "read_checks": {"review": ["review full 2"]},
                 "reads": {"review": [{"head": read, "full": True}]}}
        if checks:
            state["checks_from"] = "2026-01-01T00:00:00Z"
        state.update(over)
        goal.write(goal.state_path(SLUG), json.dumps(state))

    def git(self, *args):
        done = subprocess.run(["git"] + list(args), capture_output=True, text=True)
        if done.returncode:
            raise RuntimeError("setup: git %s: %s" % (" ".join(args), done.stderr.strip()))
        return done.stdout.strip()

    def put(self, path, text, mode="w"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, mode, newline="\n") as handle:
            handle.write(text)

    def commit(self, subject, path):
        self.git("add", "--", path)
        self.git("commit", "-q", "-m", subject, "--", path)

    def fail_hook(self):
        path = os.path.join(self.hooks, "pre-commit")
        self.put(path, "#!/bin/sh\necho %s >&2\nexit 1\n" % HOOK_WORD)
        os.chmod(path, 0o755)

    def record(self, path):
        goal.guards.add_extra(goal.state_dir(), SLUG, "touches", path, "touches +" + path)

    def pr(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                self.code = goal.cmd_pr(argparse.Namespace(slug=SLUG))
            except SystemExit as stop:
                self.code = stop.code
                if isinstance(stop.code, str):
                    print(stop.code)
            except Exception as err:
                self.code = "crash"
                print("CRASH %r" % err)
        self.out = out.getvalue()
        return self

    def saved(self):
        return goal.read(goal.state_path(SLUG))

    def nothing_pushed(self):
        refs = self.git("--git-dir", self.remote, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")
        return refs == "refs/heads/main " + self.main

    def refused(self):
        return self.code == 2 and CODE in self.out and GOAL in self.out and "Fix:" in self.out and self.nothing_pushed()

    def accepted(self):
        head = self.git("rev-parse", "HEAD")
        pushed = self.git("--git-dir", self.remote, "for-each-ref", "--format=%(objectname)", "refs/heads/loop/" + SLUG)
        return self.code == 0 and CODE not in self.out and "PR https://" in self.out and pushed == head

    def unstopped(self, tries):
        state = json.loads(self.saved())
        return state.get("tries") == tries and state.get("status") != "stopped" and not state.get("finding")


def box():
    return BOXES[-1]


def fake_run(args, cwd=None, check=False):
    if args[0] == "gh":
        return subprocess.CompletedProcess(args, 0, json.dumps({"url": "https://example.invalid/pr/1", "state": "OPEN"}), "")
    return REAL_RUN(args, cwd=cwd, check=check)


def fake_queue(op, *args):
    if op == "moved" and box().real_moved:
        return REAL_PODS.pr_queue("moved", goal.state_dir(), *args)
    return box().ahead if op == "ahead" else ""


class PodsStub:
    """(o) only: pods is set, as in a live pool, and its queue goes through the case's own routing."""

    def pr_queue(self, op, state_dir, *args):
        return fake_queue(op, *args)


def fake_regen(g, slug):
    box().regens += 1
    return g.git("rev-parse", "HEAD")


def fake_bump(g, state, head):
    box().during_bump and box().during_bump()
    return head


def fake_lane(*args):
    box().during_lane and box().during_lane()
    return box().lane


def stub():
    goal.pods, goal.run, goal.queue = None, fake_run, fake_queue
    goal.fit.budget_stop = lambda *a, **k: None
    goal.fit.owed = lambda *a: []
    goal.fit.regen = fake_regen
    goal.fit.pr_text = lambda *a: "toy body"
    goal.fit.monitor = lambda name: argparse.Namespace(pr_closing=lambda *a: [])
    goal.dlf.round_stop = lambda *a: None
    goal.role.sync = lambda base: box().sync
    goal.role.requirement_gate = lambda *a: None
    goal.role.bump_version = fake_bump
    goal.role.record = lambda state, base: state.update(pr_lane="")
    goal.role.flow_spec = lambda: {}
    goal.role.lane = None
    goal.private.pr_result = lambda *a: True
    goal.private.scan = lambda *a, **k: {"state": "clean", "hits": [], "note": "toy"}
    goal.private.refusal = lambda *a: None
    goal_steps.cover.lane = fake_lane
    goal_steps.cover.late = lambda *a: False
    goal_steps.cover.load = lambda *a: {}
    goal_steps.cover.pr_part = lambda *a: ""
    goal_steps.cover.refresh = lambda *a: None


def case_a():
    b = Box(line=None).pr()
    return b.refused() and "- Touches: a.py" in b.out and "git commit" in b.out and SUBJECT in b.out


def case_b():
    b = Box()
    b.record("b.py")
    b.fail_hook()
    b.pr()
    return b.refused() and "b.py" in b.out and CODE in b.saved() and HOOK_WORD not in b.saved()


def case_c():
    b = Box()
    b.git("rm", "-q", "--", GOAL)
    b.git("commit", "-q", "-m", "drop the goal file")
    b.pr()
    first = b.refused() and "git checkout" in b.out and bool(re.search("review", b.out, re.I))
    # the restore fix: the file comes back under the touches subject, yet the deletion commit leaves the review stale
    b.git("checkout", "-q", "HEAD~1", "--", GOAL)
    b.git("commit", "-q", "-m", SUBJECT, "--", GOAL)
    b.pr()
    return first and "REVIEW_STALE" in b.out and b.nothing_pushed()


def case_d():
    b = Box()
    b.during_lane = lambda: b.record("b.py")
    b.pr()
    return b.refused() and "goal.py pr %s" % SLUG in b.out and "git commit" not in b.out and SUBJECT not in b.out


def case_e():
    carried = Box().pr().accepted()
    b = Box()
    b.record("b.py")
    b.pr()
    return carried and b.accepted() and "- Touches: a.py, b.py" in b.git("show", "HEAD:" + GOAL)


def case_f():
    return Box(line="not declared", touches=()).pr().accepted()


def case_g():
    b = Box(line=None, checks=False).pr()
    return b.refused() and "git commit" in b.out and SUBJECT in b.out


def case_h():
    b = Box()
    head = b.git("rev-parse", "HEAD")
    del os.environ["LOOP_ROLE"]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            goal.cmd_touches(argparse.Namespace(slug=SLUG, add="b.py", why="toy"))
    finally:
        os.environ["LOOP_ROLE"] = "worker"
    recorded = "b.py" in goal.guards.extra(goal.state_dir(), SLUG)["touches"]
    return recorded and b.git("rev-parse", "HEAD") == head and not b.git("status", "--porcelain", "--", GOAL)


def case_i():
    b = Box(tries=2)
    b.lane = ("fail", "LANE failed: row-x", ["row-x"])
    b.during_lane = lambda: b.record("b.py")
    b.pr()
    return b.refused() and b.unstopped(2) and "git commit" in b.out


def case_i_free():
    b = Box(tries=2)
    b.lane = ("fail", "LANE failed: LANE_DIED", ["LANE_DIED: no exit status"])
    b.during_lane = lambda: b.record("b.py")
    b.pr()
    return CODE not in b.out and "TRY NOT COUNTED" in b.out and b.unstopped(2) and b.nothing_pushed()


def case_j():
    b = Box(tries=2)
    b.record("b.py")
    b.sync = ("conflict", "x.py")
    b.pr()
    return b.refused() and b.unstopped(2) and "git commit" in b.out


def case_k():
    b = Box(line=None).pr()
    b.put(GOAL, goal_text("a.py"))
    b.commit(SUBJECT, GOAL)
    b.pr()
    return b.accepted() and "REVIEW_" not in b.out


def case_l():
    b = Box()
    b.during_bump = lambda: b.record("b.py")
    b.pr()
    return b.refused() and b.regens == 0


def case_m():
    b = Box()
    b.put(GOAL, "A note that is not about touches.\n", "a")
    b.fail_hook()
    b.pr()
    return CODE not in b.out and "REFUSED: git commit" in b.out and b.nothing_pushed()


def case_n():
    b = Box()
    b.put(GOAL, goal_text("a.py", "Given another toy, when it runs, then it passes."))
    b.commit("edit a done line", GOAL)
    b.record("b.py")
    b.pr()
    return b.refused() and b.unstopped(0)


def case_o():
    """The one early stop that can reach fail_stop is queue("moved") past max_moved on the last try, at both of its sites."""
    try:
        b = Box(tries=2, moved=5)
        b.real_moved, b.sync = True, ("conflict", "x.py")
        b.record("b.py")
        goal.pods = PodsStub()
        b.pr()
        conflict = b.refused() and b.unstopped(2)
        if not conflict:
            print("  conflict site: " + " | ".join(b.out.strip().splitlines()[-3:]))
        b = Box(tries=2, moved=5)
        b.real_moved, b.ahead = True, True
        b.lane = ("fail", "LANE failed: row-x", ["row-x"])
        b.during_lane = lambda: b.record("b.py")
        goal.pods = PodsStub()
        b.pr()
        return conflict and b.refused() and b.unstopped(2)
    finally:
        goal.pods = None


CASES = (
    ("a", "no Touches line and a recorded path: refused, nothing pushed", case_a),
    ("b", "a failed touches commit leaves a path out: refused, no hook output saved", case_b),
    ("c", "a committed deletion of the goal file: refused; the restore leaves the review stale", case_c),
    ("d", "a path recorded while the lane runs: refused before the push", case_d),
    ("e", "a head that carries every recorded path: accepted", case_e),
    ("f", "no recorded touches and 'not declared': accepted", case_f),
    ("g", "no checks_from and a path the line lacks: refused", case_g),
    ("h", "goal.py touches leaves HEAD unchanged", case_h),
    ("i", "lane failure on the last try: refused, no try used, no finding pushed", case_i),
    ("i, free", "a lane failure that uses no try keeps today's reply", case_i_free),
    ("j", "merge conflict on the last try: refused before the conflict stop", case_j),
    ("k", "after the hand commit, pr passes the review check and is accepted", case_k),
    ("l", "a path recorded before regen: refused before regen", case_l),
    ("m", "a failed touches commit with every path carried keeps today's refusal", case_m),
    ("n", "changed done lines and a path the line lacks: refused before the frozen stop", case_n),
    ("o", "moved past its cap on the last try: refused first, no finding pushed", case_o),
)


def main():
    stub()
    start, fails, marks = os.getcwd(), [], []
    for letter, title, case in CASES:
        try:
            ok, detail = case(), ""
        except (SystemExit, Exception) as err:
            ok, detail = False, "%s: %s" % (type(err).__name__, err)
        print("%s: (%s) %s" % ("PASS" if ok else "FAIL", letter, title))
        marks.append("(%s) %s" % (letter, "PASS" if ok else "FAIL"))
        if not ok:
            fails.append(letter)
            tail = detail or (BOXES and " | ".join(box().out.strip().splitlines()[-4:])) or "no output"
            print("  exit %r; %s" % (BOXES and box().code, tail))
        os.chdir(start)
        for done in BOXES:
            shutil.rmtree(done.top, ignore_errors=True)
        del BOXES[:]
    print("%d of %d cases failed" % (len(fails), len(CASES)))
    print("SUMMARY: " + "; ".join(marks))
    shutil.rmtree(TEMP_HOME, ignore_errors=True)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
