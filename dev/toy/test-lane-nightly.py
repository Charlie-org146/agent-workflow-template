#!/usr/bin/env python3
# reads: skills/workflow-regression/scripts/regression.py skills/workflow-regression/scripts/completion.py
# reads: skills/workflow-delivery/scripts/cover_claims.py skills/workflow-delivery/scripts/cover.py dev/toy/lvl_fixture.py
"""v110-local-lane-nightly: the goal lane (`run land --reuse --tier goal`) leaves out the rows regression-limits.tsv lists nightly,
as the pull request shards do, and says which; the nightly run, an explicit --ids list and the release step's lane keep them; a
protected row stays; the cover claims no nightly row as local.
usage: test-lane-nightly.py   (TOY_SCRIPTS_FROM=<a checkout> points it at another tree's scripts: the red run on main uses a separate clone)

Every repository is a temporary one with its own HOME, a stand-in gh, no network and an environment built from scratch (TD3581):
no variable of the caller reaches a row."""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.environ.get("TOY_SCRIPTS_FROM") or os.path.abspath(os.path.join(HERE, "..", ".."))  # the tree whose scripts run
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import lvl_fixture  # noqa: E402

lvl_fixture.REG = os.path.join(TREE, "skills", "workflow-regression", "scripts")
lvl_fixture.DELIVERY = os.path.join(TREE, "skills", "workflow-delivery", "scripts")
from lvl_fixture import DELIVERY, RISKS, Repo, check, done, entry, row, sha  # noqa: E402

FLOW = ".github/workflows/regression-pr.yml"
with open(os.path.join(TREE, FLOW), newline="") as handle:
    OURS = handle.read()  # the tree's own pull request workflow, byte for byte: the cover pins its sha1

SAFE_PATH = os.pathsep.join([os.path.dirname(sys.executable), "/usr/bin", "/bin", "/usr/local/bin", "/opt/homebrew/bin"])


def minimal(repo):
    """The repository's environment, rebuilt from scratch: only what a row, git and the lane need (TD3581)."""
    repo.env = {"PATH": os.pathsep.join([os.path.join(repo.top, "bin"), SAFE_PATH]), "HOME": repo.home, "USERPROFILE": repo.home, "LVL_GH": repo.answers,
                "PYTHONDONTWRITEBYTECODE": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.test",
                "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.test", "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_TERMINAL_PROMPT": "0", "LOOP_PRIVATE_NAMES": os.devnull, "LOOP_LANES_DIR": os.path.join(repo.top, "lanes"),
                "LOOP_FREE_PCT": "100", "LOOP_MEMLINE_GAP": "0"}
    return repo


def levelled(specs, armed=True):
    """A repository whose rows each name their own data file. specs: (id, level, risk). armed False writes no pull request workflow."""
    rows, entries = [], []
    for key, level, risk in specs:
        rows.append(row(key, "land", command="test -f data/%s" % key))
        timed = dict(seconds="1.0", cmdhash=sha("test -f data/%s" % key), reason="time:1.0") if level == "L0" else {}
        entries.append(entry(key, "land", level, risk, **timed))
    rows.append(row("lvl-armed", command="test -f data/lvl-armed"))
    entries.append(entry("lvl-armed"))
    repo = minimal(Repo(rows, entries, [x for x in RISKS if not x.startswith("row")]))
    for r in rows:
        repo.write("data/" + r["id"], r["id"])
    if armed:
        repo.write(FLOW, OURS)
    repo.commit()
    repo.git("checkout", "-q", "-b", "loop/nl")
    return repo


def ran(said):
    return {m for m in re.findall(r"^(?:PASS|FAIL|KNOWN) ([A-Za-z0-9-]+)$", said, re.M)}


SPECS = [("zero", "L0", "none"), ("one", "L1", "none"), ("hidden", "L1", "private")]
GOAL = ("run", "land", "--reuse", "--tier", "goal")


def limited(specs, listed="one\thidden", armed=True):
    repo = levelled(specs, armed)
    repo.write(".loop/regression-limits.tsv", "# id\tlimit\treason\n" + "".join("%s\tnightly\tfixture\n" % k for k in listed.split("\t")))
    repo.commit("limits")
    for r in repo.rows().values():
        repo.write("data/" + r["id"], r["id"] + " changed\n")
    repo.commit("touch every row")
    return repo


def lane_cases():
    repo = limited(SPECS)
    rc, said = repo.run(*GOAL)
    check("one" not in ran(said) and {"zero", "lvl-armed"} <= ran(said),
          "a: the goal lane leaves out the row listed nightly, and the other rows still run", said)
    check(re.search(r"^LEFT OUT 1 nightly rows \(regression-limits.tsv; they still run in the nightly run\): one$", said, re.M) is not None,
          "a: the goal lane says which row it left out and why (the LEFT OUT line)", said)
    check("hidden" in ran(said) and "UNPROVEN one" not in said and "one" not in ran(said),
          "b: a protected (private) row listed nightly stays in the lane, and the dropped row is not reported unproven", said)
    repo.close()

    repo = limited(SPECS)
    rc, said = repo.run("run", "L1")
    check("one" in ran(said) and "LEFT OUT" not in said, "c: a typed level run (the nightly side) still runs the nightly-listed row", said)
    rc, said = repo.run(*GOAL, "--ids", "one")
    check("one" in ran(said) and "LEFT OUT" not in said, "d: an explicit --ids list keeps naming the nightly-listed row", said)
    repo.close()

    repo = limited(SPECS)  # a fresh repository: no earlier run's reuse record
    rc, said = repo.run("run", "nightly", "--reuse", "--tier", "goal")
    check("one" in ran(said) and "LEFT OUT" not in said,
          "h: the release step's lane form (run nightly --reuse --tier goal) keeps the nightly-listed row", said)
    repo.close()

    repo = limited(SPECS)  # an unproven row (no seen-failing date) still fails the nightly run, and the goal lane too
    table = repo.read(".loop/regression.tsv")
    repo.write(".loop/regression.tsv", table + "\t".join(row("unp", command="test -f data/unp", seen="").values()) + "\n")
    repo.record(list(repo.entries().values()) + [entry("unp")])
    repo.write("data/unp", "unp changed\n")
    repo.commit("an unproven row")
    rc, said = repo.run("run", "nightly", "--reuse", "--tier", "goal")
    check(rc == 1 and "UNPROVEN unp" in said, "run nightly still fails on an UNPROVEN row (a dropped nightly row is not what it fails on)", (rc, said))
    repo.close()

    repo = limited(SPECS, armed=False)  # no armed table: a security or private row listed nightly still stays in the goal lane
    rc, said = repo.run(*GOAL)
    check("hidden" in ran(said) and "one" not in ran(said) and "LEFT OUT 1 nightly rows" in said and said.count("hidden") >= 1,
          "U: with the table not armed, the goal lane still runs the private row listed nightly and leaves out only the untagged one", said)
    repo.close()

    repo = levelled(SPECS)  # retag: the base tags hidden private; this branch removes the tag, and the row is listed nightly
    repo.git("update-ref", "refs/remotes/origin/main", "main")
    repo.write(".loop/regression-limits.tsv", "# id\tlimit\treason\none\tnightly\tfixture\nhidden\tnightly\tfixture\n")
    entries = repo.entries()
    entries["hidden"]["risk"] = "none"
    repo.record(list(entries.values()))
    for r in repo.rows().values():
        repo.write("data/" + r["id"], r["id"] + " changed\n")
    repo.commit("this branch lists two rows nightly, removes hidden's tag and touches every row")
    rc, said = repo.run(*GOAL)
    check(rc != 0 and "LEVELS_LOWERED hidden" in said and not ran(said),
          "R: a branch that removes a base-tagged row's tag is refused by the levels gate (LEVELS_LOWERED), so the goal lane never goes green without the row", (rc, said))
    sys.path.insert(0, lvl_fixture.REG)
    import completion
    left_out = getattr(completion, "lane_left_out", None)  # main has none: the red case prints its own FAIL line
    check(left_out is not None and left_out(repo.path) == {"one"},
          "R: on that same repository (the base tags the row, this branch removes the tag, the row is listed nightly) lane_left_out returns only the untagged row: the base lookup is real", left_out and left_out(repo.path))
    gitw = os.path.join(repo.top, "gitw")  # a git that cannot read the base's level record, though the ref and the record are there
    os.makedirs(gitw)
    real_git = shutil.which("git", path=SAFE_PATH)
    with open(os.path.join(gitw, "git"), "w") as handle:
        handle.write('#!/bin/bash\n[ "$1" = show ] && [ "$2" = "origin/main:.loop/regression-relevel.tsv" ] && exit 1\nexec %s "$@"\n' % real_git)
    os.chmod(os.path.join(gitw, "git"), 0o755)
    said, saved_path = [], os.environ.get("PATH", "")
    os.environ["PATH"] = gitw + os.pathsep + SAFE_PATH
    try:
        try:
            kept = left_out(repo.path, said.append)
        except TypeError:  # main's function has no say argument: the red case prints its own FAIL line
            kept = "no say argument"
    finally:
        os.environ["PATH"] = saved_path
    check(kept == set() and len(said) == 1 and said[0].startswith("KEPT every nightly row in the lane"),
          "R: only the base's level record unreadable (this branch's own is readable): the lane keeps EVERY nightly row and says so once (fail closed)", (kept, said))
    gitw2 = os.path.join(repo.top, "gitw2")  # the same, for THIS branch's own record (HEAD): the base is readable
    os.makedirs(gitw2)
    with open(os.path.join(gitw2, "git"), "w") as handle:
        handle.write('#!/bin/bash\n[ "$1" = show ] && [ "$2" = "HEAD:.loop/regression-relevel.tsv" ] && exit 1\nexec %s "$@"\n' % real_git)
    os.chmod(os.path.join(gitw2, "git"), 0o755)
    said3, saved_path = [], os.environ.get("PATH", "")
    os.environ["PATH"] = gitw2 + os.pathsep + SAFE_PATH
    try:
        try:
            kept3 = left_out(repo.path, said3.append)
        except TypeError:  # main's function has no say argument: the red case prints its own FAIL line
            kept3 = "no say argument"
    finally:
        os.environ["PATH"] = saved_path
    check(kept3 == set() and len(said3) == 1 and said3[0].startswith("KEPT every nightly row in the lane") and "HEAD" in said3[0],
          "R: HEAD's OWN level record unreadable (the base's is readable): the lane keeps EVERY nightly row and says so once (fail closed)", (kept3, said3))
    sub = os.path.join(repo.path, "sub")  # git run from a subdirectory: the record still exists at the base and must be READ, not dropped as "absent"
    os.makedirs(sub)
    def git_in_sub(*args):
        got = subprocess.run(["git"] + list(args), cwd=sub, capture_output=True, text=True, timeout=30, env=repo.env)
        return got.returncode, got.stdout
    broke_sub = []
    from_sub = completion.tagged("main", completion.reader(git_in_sub, broke_sub))
    check(from_sub == {"hidden"} and not broke_sub,
          "R: git run from a subdirectory (the root is not the working directory): the base's level record is READ and its tag counts, not dropped as absent", (from_sub, broke_sub))
    sys.path.insert(0, DELIVERY)
    import cover
    before, saved = os.getcwd(), dict(os.environ)  # the cover reads the records in the regression skill's own process: the git that cannot read the base's record is the same wrapper as above, first on PATH
    try:
        os.chdir(repo.path)
        os.environ.clear()
        os.environ.update(repo.env)
        os.environ["PATH"] = gitw + os.pathsep + SAFE_PATH
        got = cover.select(repo.path, {"base": "main"}, ["data/hidden", "data/one"])
    finally:
        os.chdir(before)
        os.environ.clear()
        os.environ.update(saved)
    check(got == ([], [], "LIST"), "R: the cover agrees: a base record that is there but unreadable claims no row (LIST)", got)
    absent = repo.git("commit-tree", "4b825dc642cb6eb9a060e54bf8d69288fbee4904", "-m", "a base with no level record").stdout.strip()
    repo.git("update-ref", "refs/remotes/origin/main", absent)  # the ref is there, the record is not: no tags from it, and no failure
    said2 = []
    try:
        gone = left_out(repo.path, said2.append)
    except TypeError:  # main's function has no say argument: the same call without it
        gone = left_out(repo.path)
    check(gone == {"one", "hidden"} and not said2,
          "R: a base that has no level record at all adds no tags and is no failure: the untagged rows (this branch's own record tags none) are still left out", (gone, said2))
    repo.close()
    tags = {"origin/main": "# id\told\tlevel\trisk\nhidden\tland\tL1\tprivate\nplain\tland\tL1\tnone\n", "HEAD": "hidden\tland\tL1\tnone\nplain\tland\tL1\tnone\n"}
    tagged = getattr(completion, "tagged", None)  # main has none: the red case prints its own FAIL line
    check(tagged is not None and tagged("main", lambda ref: (0, tags[ref])) == {"hidden"} and tagged("main", lambda ref: (1, "")) == set(),
          "R: the shared protected set is the base's tags united with this branch's (a tag removed here never unprotects a row), and an unreadable record adds none")

    repo = minimal(Repo([row("one"), row("two")], None, None))  # a repository with NO level record at all, at either ref
    repo.write(".loop/regression-limits.tsv", "# id\tlimit\treason\none\tnightly\tfixture\n")
    repo.commit()
    repo.git("update-ref", "refs/remotes/origin/main", repo.git("commit-tree", "4b825dc642cb6eb9a060e54bf8d69288fbee4904", "-m", "empty").stdout.strip())
    sys.path.insert(0, lvl_fixture.REG)
    import completion
    absent = []
    try:
        gone = completion.lane_left_out(repo.path, absent.append)
    except TypeError:  # main's function has no say argument: the same call without it
        gone = completion.lane_left_out(repo.path)
    check(gone == {"one"} and not absent,
          "b: a level record truly absent at BOTH refs is no failure: the untagged nightly row is still left out and no KEPT line is printed", (gone, absent))
    repo.close()

    repo = limited([("one", "L1", "none"), ("two", "L1", "none")], "one\ttwo")
    rc, said = repo.run(*GOAL)
    check(rc == 0 and ran(said) <= {"lvl-armed"} and "LEFT OUT 2 nightly rows" in said,
          "every row nightly: the lane leaves them out and ends cleanly", (rc, said))
    repo.close()


def cover_cases():
    sys.path.insert(0, DELIVERY)
    import cover
    repo = levelled(SPECS)
    repo.git("update-ref", "refs/remotes/origin/main", "main")
    for key in ("zero", "one", "hidden"):
        repo.write("data/" + key, key + " changed\n")
    repo.commit("touch")
    names = ["data/zero", "data/one", "data/hidden"]
    point = repo.git("rev-parse", "main").stdout.strip()
    repo.git("checkout", "-q", "-b", "base-nightly", point)
    repo.write(".loop/regression-limits.tsv", "# id\tlimit\treason\none\tnightly\tfixture\nhidden\tnightly\tfixture\n")
    repo.commit("the base lists two rows nightly")
    repo.git("update-ref", "refs/remotes/origin/main", "base-nightly")
    repo.git("checkout", "-q", "loop/nl")
    before, saved = os.getcwd(), dict(os.environ)
    try:
        os.chdir(repo.path)
        os.environ.clear()
        os.environ.update(repo.env)
        got = cover.select(repo.path, {"base": "main"}, names)
    finally:
        os.chdir(before)
        os.environ.clear()
        os.environ.update(saved)
    covered, local, code = got
    check(code == "" and "one" not in covered and "one" not in local,
          "f: a row the base lists nightly is neither covered nor local (the goal lane no longer runs it; the nightly run proves it)", got)
    check("hidden" in local and "hidden" not in covered,
          "f: a protected row listed nightly, tagged private in both the base's and this branch's level record, stays a local row", got)
    repo.close()


if __name__ == "__main__":
    lane_cases()
    cover_cases()
    sys.exit(done())
