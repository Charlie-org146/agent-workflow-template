#!/usr/bin/env python3
# reads: skills/workflow-regression/scripts/lanes_cli.py skills/workflow-regression/scripts/regression.py skills/workflow-regression/scripts/cutgate.py
# reads: skills/workflow-regression/scripts/tiers.py dev/toy/lvl_fixture.py .github/workflows/regression-pr.yml
# reads: skills/workflow-delivery/scripts/cover.py skills/workflow-delivery/scripts/cover_claims.py
"""v110-pr-reached-rows-3: a pull request runs only the rows its change reaches (L0 and L1, not L2), and main's full run is unchanged.
Cases (usage: test-pr-reached.py [reach|yml|missed|cover|main]):
  reach   line 1: the generated shard step, run on a scratch branch whose change reaches one L0, one L1 and one L2 row, runs the L0 and L1 rows and not the L2 row;
  yml     line 2: the generated text selects the reached rows (no ids --but-skips, no --ids), its whole first comment line says so, and the 45-minute cap,
          fetch-depth 0, B=-1 and the cut gate stay; the committed regression-pr.yml is the generated text;
  missed  line 3: a finished run over l1_minutes prints missed: with its three slowest rows and every chosen row ran (a cut row still fails);
  cover   cover.select() claims by the base workflow's text: the reached L1 rows on the new text, every non-skip row on an every-row text, nothing on an old
          or unreviewed text, nothing when the table is not armed here, never a skips row or the L2 row;
  main    line 5: regression.yml and lanes_cli.py are as main has them, except the two edits of v110-ci-row-issues (the push
          exclusion of --live is gone, and issues: write sits on the regression job): all the rest compared whole."""
import contextlib
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from lvl_fixture import REG, ROOT, Repo, check, done, entry, row, sha  # noqa: E402

sys.path.insert(0, REG)
import lanes_cli  # noqa: E402

FIRST = "# Written by workflow-regression (regression.py workflow). A pull request runs the rows its change reaches at L0 and L1; main's full run proves every other row."
STEP_START, STEP_END = "      - run: |\n", "      - if: always()\n        uses: actions/upload-artifact"
only = sys.argv[1] if len(sys.argv) > 1 else ""
LAST = ""


def case(name):
    return only in ("", name)


def generated(levels="L1"):
    return lanes_cli.NARROW.replace("@BASE@", "main").replace("@LEVELS@", levels)


def shard_step(text, cell):
    job = text.split("\n  shard:")[1].split("\n  affected:")[0]
    block = job.split(STEP_START, 1)[1].split(STEP_END, 1)[0]
    lines = [x[10:] if x.startswith(" " * 10) else x.strip() for x in block.splitlines()]
    step = "\n".join(lines).replace("${{ runner.temp }}", "$TEMP_DIR").replace("${{ matrix.shard }}", cell)
    if "${{" in step:
        sys.exit("FAIL: the shard step holds an Actions expression this toy does not fill in")
    return step


def scratch():
    """A repo with one L0, one L1 and one L2 row, each reaching its own file, and a branch that changes all three files."""
    rows = [row("r%d" % n, command="python3 dev/r%d.py" % n) for n in range(3)]
    entries = [entry("r0", level="L0", seconds="1.0", cmdhash=sha("python3 dev/r0.py"), reason="time:1.0"), entry("r1", level="L1"), entry("r2", level="L2")]
    repo = Repo(rows, entries, risks=["label\tsecurity\tsecurity\tfixture label"])
    shutil.copytree(REG, os.path.join(repo.path, "skills", "workflow-regression", "scripts"), ignore=shutil.ignore_patterns("__pycache__"))
    for n in range(3):
        repo.write("dev/r%d.py" % n, "print('r%d ran')\n" % n)
    repo.git("add", "-A")
    repo.git("commit", "-qm", "base")
    repo.git("checkout", "-q", "-b", "feature")
    for n in range(3):
        repo.write("dev/r%d.py" % n, "print('r%d changed')\n" % n)
    repo.git("add", "-A")
    repo.git("commit", "-qm", "change")
    return repo


def reach():
    repo = scratch()
    ran = set()
    for cell in range(8):  # each cell is a fresh runner: its own clone, no lane record, no plan cache
        here = os.path.join(tempfile.mkdtemp(prefix="pr-reached-cell-"), "repo")
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", repo.path, here], check=True, capture_output=True, env=repo.env)
        subprocess.run(["git", "branch", "main", "origin/main"], cwd=here, check=True, capture_output=True, env=repo.env)
        temp = tempfile.mkdtemp(prefix="pr-reached-temp-")
        done_ = subprocess.run(["bash", "--noprofile", "--norc", "-e", "-c", shard_step(generated("L1"), str(cell))], cwd=here, capture_output=True,
                               text=True, env=dict(repo.env, TEMP_DIR=temp, LOOP_LANES_DIR=tempfile.mkdtemp(prefix="pr-reached-lanes-")))
        ran |= {line.split()[1] for line in done_.stdout.splitlines() if line.startswith("PASS ")}
    repo.close()
    check({"r0", "r1"} <= ran and "r2" not in ran, "line 1: a change reaching an L0, an L1 and an L2 row runs the L0 and L1 rows on the shards and not the L2 row (ran %s)" % sorted(ran))


def yml():
    text = generated("L1")
    check(text.split("\n")[0] == FIRST, "line 2: the whole first comment line says the pull request runs the reached rows", text.split("\n")[0])
    check("ids --but-skips" not in text and "--ids" not in text, "line 2: the generated workflow no longer selects the id list of every row")
    check('R="python3 skills/workflow-regression/scripts/regression.py run L1 --reuse --tier goal"' in text and "B=-1  # no budget, nothing LEFT" in text and "--budget $B" in text,
          "line 2: the shard runs the reached rows at L1 with no budget, nothing LEFT")
    job = text.split("\n  shard:")[1].split("\n  affected:")[0]
    check("    timeout-minutes: 45\n" in job and "--tree --timeout 300 --budget -1 && python3 skills/workflow-regression/scripts/cutgate.py $T tree.tsv .loop/regression-skips.tsv" in job,
          "the shard job keeps its 45-minute cap and the tree leg keeps its cut gate with the skips list")
    check(text.count("fetch-depth: 0") == 3, "fetch-depth 0 stays on all three jobs, so --tier goal narrows by merge-base (%d)" % text.count("fetch-depth: 0"))
    lower = text.lower()
    check(not any(word in lower for word in ("schedule:", "tags:", "gh_token", "secrets.", "issue")), "the first line and the text add no trigger, token or secret word")
    committed = open(os.path.join(ROOT, ".github", "workflows", "regression-pr.yml"), encoding="utf-8").read().replace("\r\n", "\n")
    check(committed == generated("L1").replace("@LEVELS@", "L1") or committed == generated("nightly"),
          "the committed regression-pr.yml is the generated text (L1 on this repository's armed table)")


def legs(spans, rows):
    top = tempfile.mkdtemp(prefix="pr-reached-legs-")
    os.makedirs(os.path.join(top, ".loop"))
    for leg in [str(i) for i in range(8)] + ["tree"]:
        folder = os.path.join(top, "s", "shard-" + leg)
        os.makedirs(folder)
        with open(os.path.join(folder, "t.tsv"), "w") as out:
            out.write("".join("%s\t%s\t%s\n" % r for r in rows.get(leg, [])))
        start, end = spans.get(leg, (0, 1))
        with open(os.path.join(folder, "span.txt"), "w") as out:
            out.write("start %d\n" % (1000 + start * 60) + ("end %d 0\n" % (1000 + end * 60) if end is not None else ""))
    import cutgate  # in this process: the gate's own path check is not the point here
    here, out = os.getcwd(), io.StringIO()
    os.chdir(top)
    global LAST
    LAST = top
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cutgate.main("s/shard-[0-7]/t.tsv", "all.tsv", "skips.tsv")
    finally:
        os.chdir(here)
    return code, out.getvalue()


def missed():
    import cutgate
    even = {str(i): [("r%d" % i, 60, "RAN")] for i in range(8)}
    slow = dict(even, tree=[("big1", 250, "RAN"), ("big2", 200, "RAN"), ("big3", 150, "RAN")])
    here = os.getcwd()
    try:
        status, said = legs({"tree": (0, 11)}, slow)
        os.chdir(LAST)
        lines = cutgate.miss("s/shard-[0-7]/t.tsv", "s/shard-tree/t.tsv", 10, cutgate.read)
    finally:
        os.chdir(here)
    check(status == 0 and "missed: the three slowest rows took 10.0 of the 11.0 minutes" in lines and "slowest rows: big1 250s, big2 200s, big3 150s" in lines,
          "line 3: a finished run over l1_minutes prints missed: with its three slowest rows, and every chosen row ran (exit %d)" % status, " | ".join(lines))
    status, said = legs({"tree": (0, 11)}, dict(slow, **{"0": [("r0", 60, "RAN"), ("cut1", 0, "SEL")]}))
    check(status != 0 and "FAIL cut or not run: cut1" in said, "a chosen row that did not run (SEL, never RAN) still fails the gate", said)


def cover_repo(armed, yml, skips=(), nightly=()):
    """A repo whose base (origin/main) carries `yml` as .github/workflows/regression-pr.yml: one L0, one L1 and one L2 row, each reaching its own file."""
    rows = [row("r%d" % n, command="python3 dev/r%d.py" % n) for n in range(3)] + ([row("lvl-armed", command="true")] if armed else [])
    entries = [entry("r0", level="L0", seconds="1.0", cmdhash=sha("python3 dev/r0.py"), reason="time:1.0"), entry("r1", level="L1"), entry("r2", level="L2")]
    entries += [entry("lvl-armed", level="L1")] if armed else []
    repo = Repo(rows, entries, risks=["label\tsecurity\tsecurity\tfixture label"])
    for n in range(3):
        repo.write("dev/r%d.py" % n, "print('r%d ran')\n" % n)
    repo.write(".github/workflows/regression-pr.yml", yml)
    repo.write(".loop/regression-skips.tsv", "# id\treason\n" + "".join("%s\tskips by design\n" % one for one in skips))
    nightly and repo.write(".loop/regression-limits.tsv", "# id\tlimit\twhy\n" + "".join("%s\tnightly\tnot on the pull request\n" % one for one in nightly))
    repo.git("add", "-A")
    repo.git("commit", "-qm", "base")
    repo.git("update-ref", "refs/remotes/origin/main", "HEAD")
    repo.git("checkout", "-q", "-b", "feature")
    for n in range(3):
        repo.write("dev/r%d.py" % n, "print('r%d changed')\n" % n)
    repo.git("add", "-A")
    repo.git("commit", "-qm", "change")
    return repo


def claim(repo, names):
    sys.path.insert(0, os.path.join(ROOT, "skills", "workflow-delivery", "scripts"))
    import cover
    return cover.select(repo.path, {"base": "main"}, names)


def cover_claims():
    sys.path.insert(0, os.path.join(ROOT, "skills", "workflow-delivery", "scripts"))
    import cover  # noqa: F401
    new = open(os.path.join(ROOT, ".github", "workflows", "regression-pr.yml"), encoding="utf-8").read()
    every = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "regression-pr-every-row.fixture.txt"), encoding="utf-8").read()
    names = ["dev/r0.py", "dev/r1.py", "dev/r2.py"]
    check(cover.CLAIMS == {"533fbed6f28fac049a2bd2c45eaa3bdbffed1ac6": "none", "19b5c86b5523cea9c2219fb081e82592e9f48370": "none",
                           "9dba8a9fce3c69f87dcf261ac0044c6295c81496": "every", "77972d73c18a9235c1a3774cd88e68494871e095": "every", cover.WF_SHA[4]: "reached", cover.WF_SHA[5]: "reached"},
          "the two old L1 texts claim nothing, the two every-row texts claim every row but the skips rows, the two reached-row texts (before and after C1975) claim the reached L1 rows")
    repo = cover_repo(True, new)
    covered, local, code = claim(repo, names)
    check(code == "" and set(covered) - {"lvl-armed"} == {"r0", "r1"}, "the cover claims the L0 and L1 rows the pull request runs on the reached-row text, never the L2 row (%s %s %s)" % (covered, local, code))
    repo.close()
    repo = cover_repo(True, every)
    covered, local, code = claim(repo, names)
    check(code == "" and {"r0", "r1", "r2"} <= set(covered), "on the every-row text the cover keeps its claim of every row but the skips rows (%s %s %s)" % (covered, local, code))
    repo.close()
    old_l1 = new.replace("B=-1  # no budget, nothing LEFT", "B=866")  # stands in for an old L1 text: its sha is registered below as a "none" text
    cover.CLAIMS[hashlib.sha1(old_l1.strip().replace("\r\n", "\n").encode()).hexdigest()] = "none"
    repo = cover_repo(True, old_l1)
    covered, local, code = claim(repo, names)
    check(covered == [] and code == "OLD", "a base on an old L1 text (a none text) claims nothing and says OLD (%s %s)" % (covered, code))
    repo.close()
    repo = cover_repo(True, new + "# edited\n")
    covered, local, code = claim(repo, names)
    check(covered == [] and code == "WF", "a base on an unreviewed text claims nothing and says WF (%s %s)" % (covered, code))
    repo.close()
    real = cover.sh
    cover.sh = lambda argv, cwd=None, env=None: (1, "") if "-c" in argv and cover.PLAN in argv else real(argv, cwd, env)
    repo = cover_repo(True, new)
    covered, local, code = claim(repo, names)
    check(covered == [] and code == "REACH", "a plan that cannot be worked out says REACH, never UNARMED (%s %s)" % (covered, code))
    repo.close()
    cover.sh = real
    repo = cover_repo(False, new)
    covered, local, code = claim(repo, names)
    check(covered == [] and code == "UNARMED", "a pull request that unarms the table, on a base that says run L1: the claim is empty (%s %s)" % (covered, code))
    repo.close()
    repo = cover_repo(True, new, skips=["r1"])
    covered, local, code = claim(repo, names)
    check(code == "" and "r1" not in covered and "r1" in local, "a reached skips row is never claimed: it runs locally (%s %s)" % (covered, local))
    repo.close()
    repo = cover_repo(True, new, nightly=["r1"])
    covered, local, code = claim(repo, names)
    check(code == "" and "r1" not in covered and "r0" in covered, "a row listed nightly (off the pull request) is not claimed (%s %s %s)" % (covered, local, code))
    repo.close()
    repo = cover_repo(True, new)
    covered, local, code = claim(repo, ["dev/new_unmapped.py"])
    check(set(covered) - {"lvl-armed"} <= {"r0", "r1"} and "r2" not in covered, "an unmapped change claims at most the L1 rows, never the L2 row (%s %s %s)" % (covered, local, code))
    repo.close()


def main():
    def git_main(*args):
        for ref in ("origin/main", "main"):
            got = subprocess.run(["git", "show", ref + ":" + args[0]], cwd=ROOT, capture_output=True, text=True)
            if got.returncode == 0:
                return got.stdout
        return None
    base = git_main(".github/workflows/regression.yml")
    now = open(os.path.join(ROOT, ".github", "workflows", "regression.yml"), encoding="utf-8", newline="").read()
    if base is None:
        print("NOTE: no main ref in this checkout; the regression.yml and push-patch comparison is not made")
        return
    def same(text):  # the two edits of v110-ci-row-issues taken out of both texts: the permissions blocks and the push exclusion of L
        text = text.replace("\r\n", "\n").replace(" && github.event_name != 'push'", "")
        return re.sub(r"^( *)permissions:\n(?:\1  .+\n)+", "", text, flags=re.M)
    check(same(base) == same(now), "line 5: regression.yml is as main has it, bar the permissions blocks and the push exclusion (the full run and its gate are unchanged)")
    check("event_name != 'push'" not in now, "line 5: main's push run is live: the written L has no push exclusion")

    def grants(text):  # {"top" or job: its permissions lines}: every permissions block of a workflow, by where it sits
        text = text.replace("\r\n", "\n")
        top, _, jobs = text.partition("\njobs:\n")
        found = {"top": re.findall(r"^permissions:\n((?:  .+\n)+)", top + "\n", re.M)}
        for part in re.split(r"\n  (?=[A-Za-z0-9_-]+:\n    )", jobs):
            found[part.split(":", 1)[0].strip()] = re.findall(r"^    permissions:\n((?:      .+\n)+)", part + "\n", re.M)
        return found
    got, was = grants(now), grants(base)
    check(got["top"] == ["  contents: read\n"], "line 5: permissions, workflow level: contents: read and nothing else (%r)" % (got["top"],))
    check(got["regression"] == ["      contents: read\n      issues: write\n      pull-requests: read\n"],
          "line 5: permissions, regression job: exactly contents read, issues write, pull-requests read (%r)" % (got["regression"],))
    others = {job: block for job, block in got.items() if job not in ("top", "regression")}
    check(others == {job: block for job, block in was.items() if job not in ("top", "regression")},
          "line 5: permissions: every other job of regression.yml has exactly the grants main gave it, so none gained a write")
    pr_now = open(os.path.join(ROOT, ".github", "workflows", "regression-pr.yml"), encoding="utf-8", newline="").read()
    pr_base = git_main(".github/workflows/regression-pr.yml") or ""
    check(grants(pr_now) == grants(pr_base) and "write" not in "".join(sum(grants(pr_now).values(), [])),
          "line 5: permissions: regression-pr.yml has the grants main gave it and none is a write")
    old = git_main("skills/workflow-regression/scripts/lanes_cli.py") or ""
    new = open(os.path.join(REG, "lanes_cli.py"), encoding="utf-8", newline="").read()

    def patch(text):
        text = text.replace("\r\n", "\n")
        text = re.sub(r"    text = open\(main_path\).*# a push run is dry.*\n.*\n.*\n", "", text)  # v110-ci-row-issues: the push exclusion is gone
        return text.split("    code = write_main()", 1)[1].split('    path = os.path.join(base, "regression-pr.yml")', 1)[0] if "    code = write_main()" in text else None
    check(patch(old) is not None and patch(old) == patch(new), "line 5: lanes_cli.py around the regression.yml patches is as main has it, bar the removed push exclusion")


if case("reach"):
    reach()
if case("yml"):
    yml()
if case("missed"):
    missed()
if case("cover"):
    cover_claims()
if case("main"):
    main()
sys.exit(done())
