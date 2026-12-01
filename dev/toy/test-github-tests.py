#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-regression/scripts/regression.py skills/workflow-regression/scripts/lanes_cli.py skills/workflow-release/scripts/autorelease.py skills/workflow-delivery/scripts/cover.py skills/workflow-delivery/scripts/sizing.py
"""github-tests (task 20, QUICK-3, QUICK-5): usage test-github-tests.py CASE   (case: ids, merge, route, size, page).

A goal's test step keeps only the rows GitHub cannot run; every other row runs on the pull request's shards on the exact head.
Every case uses a fake gh and a temp repo, never the network. GH_TOY_SCRIPTS points a case at a copy of the scripts folder
(the planted break: the same toy is run red against a copy with the change reverted, then green against the tree)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
scripts = os.environ.get("GH_TOY_SCRIPTS") or os.path.join(root, "skills")
REG = os.path.join(scripts, "workflow-regression", "scripts", "regression.py")
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def repo(rows, limits=""):
    here = tempfile.mkdtemp(prefix="github-tests-")
    env = dict(os.environ, LOOP_FREE_GB="100", LOOP_ROLE="", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e.x",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e.x")
    env.pop("LOOP_PR_SHARD", None)
    for step in (["git", "init", "-q", "-b", "main"], ["git", "config", "commit.gpgsign", "false"]):
        subprocess.run(step, cwd=here, check=True, capture_output=True)
    os.makedirs(os.path.join(here, ".loop"))
    with open(os.path.join(here, ".loop", "regression.tsv"), "w") as handle:
        handle.write("# id\tlevel\tcommand\tgoal\tseen_red\tdescription\tcategory\tlink\n")
        handle.writelines("%s\tland\t%s\t\t2026-01-01\tx\tcriterion\t\n" % row for row in rows)
    if limits:
        with open(os.path.join(here, ".loop", "regression-limits.tsv"), "w") as handle:
            handle.write(limits)
    subprocess.run(["git", "add", "-A"], cwd=here, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-qm", "rows"], cwd=here, check=True, capture_output=True, env=env)
    return here, env


def case_ids():
    here, env = repo([("plain", "exit 0"), ("night", "exit 0"), ("late", "exit 0"), ("whole", "bash dev/toy/tree-once.sh")],
                     "# id\tlimit\treason\nnight\tnightly\tnightly row\n")
    os.makedirs(os.path.join(here, "dev", "toy"))
    with open(os.path.join(here, "dev", "toy", "tree-once.sh"), "w") as handle:
        handle.write("exit 0\n")
    subprocess.run(["git", "add", "-A"], cwd=here, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-qm", "tree row"], cwd=here, check=True, capture_output=True, env=env)
    times = os.path.join(here, "t.tsv")

    def run(*args, shard="0/2"):
        open(times, "w").close()
        done = subprocess.run([sys.executable, REG, "run", "--timeout", "30"] + list(args), cwd=here,
                              env=dict(env, LOOP_PR_SHARD=shard, LOOP_ROW_TIMES=times), capture_output=True, text=True, timeout=120)
        return done.stdout + done.stderr

    both = run("--ids", "plain,night,late", shard="0/1")
    split = run("--ids", "plain,night,late", shard="0/2") + run("--ids", "plain,night,late", shard="1/2")
    check("PASS night" in split and split.count("PASS") == 3, "a sharded run with --ids runs the nightly row too, every named row in exactly one shard (ids)")
    without = run("land", "--reuse", shard="0/2") + run("land", "--reuse", shard="1/2")
    check("PASS night" not in without and "night" not in without.replace("nightly", ""), "without --ids a sharded run still drops the nightly row")
    probe = ("import sys, os; sys.path.insert(0, %r); sys.dont_write_bytecode = True; import regression\n"
             "calls = []\nregression.slots.acquire = lambda *a, **k: calls.append('slot')\n"
             "regression.lanes_cli.wait_memory = lambda *a, **k: calls.append('memory')\n"
             "sys.argv = ['regression.py', 'run', '--timeout', '30'] + sys.argv[1:]\n"
             "regression.main()\nprint('CALLS', ','.join(calls) or 'none')\n") % os.path.dirname(REG)

    def calls(*args, shard):
        open(times, "w").close()
        done = subprocess.run([sys.executable, "-c", probe] + list(args), cwd=here, env=dict(env, LOOP_PR_SHARD=shard, LOOP_ROW_TIMES=times),
                              capture_output=True, text=True, timeout=120)
        return [x for x in (done.stdout + done.stderr).splitlines() if x.startswith("CALLS")]
    check(calls("--ids", "whole", "--tree", shard="0/1") == ["CALLS none"], "a tree shard run with --ids asks for no slot and no memory wait on a runner (ids)")
    check(calls("--ids", "plain,night,late", shard="0/2") == ["CALLS none"], "a numbered shard run with --ids asks for no slot and no memory wait on a runner (ids)")
    check(calls("--ids", "plain", shard="0/1") == ["CALLS memory,slot"], "negative control: an ids run outside a PR shard still waits for memory and a slot (ids)")
    empty = subprocess.run([sys.executable, REG, "run", "--ids", ""], cwd=here, env=env, capture_output=True, text=True, timeout=60)
    check(empty.returncode != 0 and "REFUSED: --ids names no row" in empty.stdout + empty.stderr, "an empty --ids refuses with one named line (ids)")
    os.makedirs(os.path.join(here, ".loop"), exist_ok=True)
    with open(os.path.join(here, ".loop", "regression-skips.tsv"), "w") as handle:
        handle.write("# id\treason\nlate\tmacOS only\n")
    listing = lambda *a: subprocess.run([sys.executable, REG, "ids"] + list(a), cwd=here, env=env, capture_output=True, text=True, timeout=60)
    check(listing("--but-skips").stdout.strip().split(",") == ["plain", "night", "whole"] and "late" in listing().stdout, "ids --but-skips leaves the skips rows out and plain ids keeps them (ids)")
    with open(os.path.join(here, ".loop", "regression-skips.tsv"), "w") as handle:
        handle.write("# id\treason\nplain\tx\nnight\tx\nlate\tx\nwhole\tx\n")
    gone = listing("--but-skips")
    check(gone.returncode != 0 and "REFUSED: no row is left to run" in gone.stderr, "ids with every row skipped refuses with one named line (ids)")
    check("slot" not in both.lower() and "waiting" not in both.lower(), "a sharded ids run does not wait for a slot or memory on a runner")


def case_merge():
    sys.path.insert(0, os.path.join(scripts, "workflow-release", "scripts"))
    sys.dont_write_bytecode = True
    import autorelease as ar

    class Fake:
        @staticmethod
        def required_checks(top, base):
            return (["affected", "small", "shard (0)", "shard (tree)"], [])
    ar.sibling = lambda name: (Fake, None)
    ar.main_reds = lambda top, base, info, names: None
    top = tempfile.mkdtemp(prefix="github-tests-top-")
    for step in (["git", "init", "-q", "-b", "main"], ["git", "config", "commit.gpgsign", "false"]):
        subprocess.run(step, cwd=top, check=True, capture_output=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@e.x", "commit", "-q", "--allow-empty", "-m", "one"], cwd=top, check=True, capture_output=True)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=top, capture_output=True, text=True).stdout.strip()

    def info(**over):
        rollup = {"affected": "SUCCESS", "small": "SKIPPED", "shard (0)": "SUCCESS", "shard (tree)": "SUCCESS"}
        rollup.update(over)
        return {"headRefOid": head, "statusCheckRollup": [
            {"name": k, "conclusion": v if v not in ("PENDING",) else "", "status": "COMPLETED" if v != "PENDING" else "IN_PROGRESS"}
            for k, v in rollup.items() if v != "ABSENT"]}
    check(ar.go_gate(top, "main", info(), head) is None, "a green full GitHub run on the exact head merges, `small` is SKIPPED on a pull request (merge)")
    check("CI_PENDING" in (ar.go_gate(top, "main", info(**{"shard (0)": "PENDING"}), head) or ""), "a pending shard refuses with CI_PENDING (merge)")
    check("CI_RED" in (ar.go_gate(top, "main", info(**{"shard (0)": "FAILURE"}), head) or ""), "a red shard refuses with CI_RED (merge)")
    check("CI_MISSING" in (ar.go_gate(top, "main", info(**{"affected": "ABSENT"}), head) or ""), "a missing required check refuses with CI_MISSING (merge)")
    why = ar.go_gate(top, "main", info(**{"shard (0)": "SKIPPED"}), head) or ""
    check("CI_SKIPPED" in why and "shard (0)" in why and "Fix:" in why, "a SKIPPED shard refuses with CI_SKIPPED, names the check and says how to fix it (merge)")
    check("CI_SKIPPED" in (ar.go_gate(top, "main", info(affected="NEUTRAL"), head) or ""), "a NEUTRAL affected check refuses with CI_SKIPPED (merge)")
    ar.main_reds = lambda top, base, info, names: (["x"], ["u"])
    check("CI_SKIPPED" in (ar.go_gate(top, "main", info(**{"shard (0)": "SKIPPED"}), head) or ""), "a known main red does not waive CI_SKIPPED (merge)")
    ar.main_reds = lambda top, base, info, names: None
    runs = os.path.join(top, ".git", "loop", "runs")
    os.makedirs(runs)

    def claim(result, at=head):
        with open(os.path.join(runs, "g.cover.json"), "w") as out:
            json.dump({"claim": {"head": at, "covered": ["a"], "local": ["b"], "result": result}} if result is not None else {"off": {"qa": "GHDIR"}}, out)
    check("CI_LOCAL_MISSING" in (ar.go_gate(top, "main", info(), head, "g") or ""), "a goal with no run record at all refuses with CI_LOCAL_MISSING: the gate fails closed (merge)")
    claim(None)
    check(ar.go_gate(top, "main", info(), head, "g") is None, "a goal whose record says route local (the full lane ran) merges on the GitHub run (merge)")
    claim("RESULT 2 passed (0 reused), 0 known, 0 failed, 0 unproven")
    check(ar.go_gate(top, "main", info(), head, "g") is None, "a goal whose local-only run passed merges (merge)")
    claim("")
    check("CI_LOCAL_MISSING" in (ar.go_gate(top, "main", info(), head, "g") or ""), "a claim with no local-only RESULT refuses with CI_LOCAL_MISSING (merge)")
    claim("RESULT 1 passed (0 reused), 0 known, 1 failed, 0 unproven")
    check("CI_LOCAL_MISSING" in (ar.go_gate(top, "main", info(), head, "g") or ""), "a red local-only run refuses with CI_LOCAL_MISSING even on a green GitHub run (merge)")
    claim("RESULT 2 passed (0 reused), 0 known, 0 failed, 0 unproven", at="b" * 40)
    check("CI_LOCAL_MISSING" in (ar.go_gate(top, "main", info(), head, "g") or ""), "a passing local run on a head the pull request does not contain refuses (merge)")


def case_route():
    sys.path.insert(0, os.path.join(scripts, "workflow-delivery", "scripts"))
    sys.dont_write_bytecode = True
    import cover
    here, env = repo([("a", "exit 0"), ("r1", "exit 0"), ("s1", "exit 0"), ("s2", "exit 0")])
    with open(os.path.join(here, ".loop", "regression.tsv"), "a") as handle:
        handle.write("dr\tdraft\texit 0\t\t2026-01-01\tx\tcriterion\t\n")
    with open(os.path.join(here, ".loop", "regression-skips.tsv"), "w") as handle:
        handle.write("# id\treason\ns1\tmacOS only\ns2\tlive codex\n")
    os.makedirs(os.path.join(here, ".github", "workflows"))  # the base's workflow text decides what a claim may name (cover.mode_of): the every-row text claims every row but the skips rows
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "regression-pr-every-row.fixture.txt"), os.path.join(here, ".github", "workflows", "regression-pr.yml"))
    for step in (["git", "add", "-A"], ["git", "commit", "-qm", "skips"], ["git", "update-ref", "refs/remotes/origin/main", "HEAD"]):
        subprocess.run(step, cwd=here, check=True, capture_output=True, env=env)
    real = cover.sh
    reply = {"out": "AFFECTED 2 of 5 rows (r1, s1): x", "rc": 0}
    cover.sh = lambda argv, cwd=None, env=None: (reply["rc"], reply["out"]) if "lanes_cli.py" in " ".join(argv) else real(argv, cwd, env)
    covered, local, code = cover.select(here, {"base": "main"}, ["dev/x.sh"])
    check(code == "" and local == ["s1"] and covered == ["a", "r1"], "the local set is the skips rows the change reaches; every other row is covered, a draft row is neither (route): %s %s %s" % (covered, local, code))
    reply["out"] = "UNMAPPED dev/y.sh"
    covered, local, code = cover.select(here, {"base": "main"}, ["dev/y.sh"])
    check(code == "" and local == ["s1", "s2"], "an unmapped change has every skips row as its local set (route): %s %s" % (local, code))
    reply["rc"], reply["out"] = 1, ""
    check(cover.select(here, {"base": "main"}, ["dev/z.sh"])[2] == "REACH", "a failed reach call keeps the full lane: code REACH (route)")
    check(cover.route_local("PRIV").startswith("route: local (why: PRIV: "), "a local route names its code and plain meaning (route)")
    check(cover.route_line("x") == "route: github (why: x)", "the github route names why (route)")
    cover.sh = real
    runs = tempfile.mkdtemp(prefix="github-tests-runs-")
    cover.save(runs, "g", {"claim": {"head": "h", "covered": ["a"], "local": ["s1"], "result": "RESULT 1 passed, 0 known, 0 failed, 0 unproven", "step": "qa", "ran": []}})
    cover.off(runs, "g", "qa", "GH")
    kept = cover.load(runs, "g")
    check("claim" not in kept and kept["lost"]["qa"]["result"].startswith("RESULT 1 passed") and kept["route"]["qa"].startswith("route: local"),
          "a dropped claim leaves its local-only RESULT and the local route on the record (route)")


def case_size():
    sys.path.insert(0, os.path.join(scripts, "workflow-delivery", "scripts"))
    sys.dont_write_bytecode = True
    import cover
    import sizing
    table = json.load(open(os.path.join(root, ".loop", "config.json")))["checks_by_size"]
    got, why = sizing.validate(table)
    check(got and all(got[s]["full-test-run"] == "github" for s in ("small", "medium", "large")), "the size table gives every size the full-test-run form github (size): %s" % why)
    check("github" in got["forms"]["full-test-run"] and got["forms"]["full-test-run"]["github"]["passes"] == got["forms"]["full-test-run"]["full"]["passes"],
          "the github form has the same pass count as full, so it is not light (size)")
    bad = json.loads(json.dumps(table))
    bad["small"]["build-gate"] = "github"
    check(sizing.validate(bad)[0] is None, "another fixed check may not take the github form (size)")
    bad = json.loads(json.dumps(table))
    bad["medium"]["full-test-run"] = "none"
    check(sizing.validate(bad)[0] is None, "a fixed check still may not be lightened to a form that is not full or github (size)")
    here, env = repo([("a", "exit 0")])
    os.chdir(here)
    state = {"slug": "g", "sized": {"checks": {"full-test-run": {"form": "github"}}}}
    old = {"slug": "g", "sized": {"checks": {"full-test-run": {"form": "full"}}}}
    r = sizing.runs()
    os.makedirs(r, exist_ok=True)
    check(not sizing.full_without_run(state, ["full-test-run", "full", "1"]), "a full CHECK line with no cover claim (the full lane ran) is not refused (size)")
    cover.save(r, "g", {"claim": {"head": "h", "covered": [], "local": [], "result": "RESULT 0 passed"}})
    check(sizing.full_without_run(state, ["full-test-run", "full", "1"]), "a full CHECK line on the github route (a cover claim) is refused: no full local run happened (size)")
    check(not sizing.full_without_run(old, ["full-test-run", "full", "1"]), "a goal still stored on the old form full keeps its full CHECK line even with a claim (size)")
    check(not sizing.full_without_run(state, ["full-test-run", "github", "1"]) and not sizing.full_without_run(state, ["build-gate", "full", "1"]),
          "a github CHECK line and other checks are not refused (size)")


def case_down():
    sys.path.insert(0, os.path.join(scripts, "workflow-delivery", "scripts"))
    sys.dont_write_bytecode = True
    import cover
    here, env = repo([("a", "exit 0")])
    fake = tempfile.mkdtemp(prefix="github-tests-gh-")
    with open(os.path.join(fake, "gh"), "w") as handle:
        handle.write("#!/bin/sh\nexit 1\n")  # a fake gh that fails: GitHub is unavailable
    os.chmod(os.path.join(fake, "gh"), 0o755)
    os.environ["PATH"] = fake + os.pathsep + os.environ["PATH"]
    subprocess.run(["git", "remote", "add", "origin", "https://example.com/x.git"], cwd=here, check=True, capture_output=True)
    check(cover.facts(here, {"base": "main", "regression_runs": "actions"})[0] == "GH", "an origin that is not GitHub is the local route, code GH (down)")
    subprocess.run(["git", "remote", "set-url", "origin", "https://github.com/o/r.git"], cwd=here, check=True, capture_output=True)
    check(cover.facts(here, {"base": "main", "regression_runs": "local"})[0] == "RUNS", "Actions is not the run source: the local route, code RUNS (down)")
    check(cover.ruleset(here) == "RULE", "gh fails: the required checks cannot be read, code RULE, the local route (down)")
    runs = tempfile.mkdtemp(prefix="github-tests-runs-")
    for code in ("GH", "RUNS", "RULE", "FETCH"):
        cover.off(runs, "g", "qa", code)
        line = cover.load(runs, "g")["route"]["qa"]
        check(line.startswith("route: local (why: %s: " % code) and "name" not in line.lower(), "the record names the local route and why for %s (down): %s" % (code, line))


CASES = {"ids": case_ids, "merge": case_merge, "route": case_route, "size": case_size, "down": case_down}
if len(sys.argv) < 2 or sys.argv[1] not in CASES:
    print("usage: test-github-tests.py %s" % "|".join(CASES))
    sys.exit(2)
CASES[sys.argv[1]]()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
