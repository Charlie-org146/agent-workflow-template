#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-release/scripts/promote.py skills/workflow-release/scripts/promote_settings.py skills/workflow-delivery/scripts/cover.py
"""promote (task 16 goal 1, done lines 6 to 10 and 14): usage test-promote.py CASE   (case: ok, red, skips, notmain, mismatch, health, cover, start, openissue).

The promotion gate with a fake gh (a script on PATH answering from files): no network, no live GitHub call. GH_TOY_SCRIPTS points a case at a copy of
the skills folder (the planted break: the same toy is run red against a copy with the gate line removed, then green against the tree)."""
import json
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
skills = os.environ.get("GH_TOY_SCRIPTS") or os.path.join(root, "skills")
PROMOTE = os.path.join(skills, "workflow-release", "scripts", "promote.py")
SETTINGS = os.path.join(skills, "workflow-release", "scripts", "promote_settings.py")
failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def git(here, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e.x", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e.x")
    return subprocess.run(["git", "-c", "commit.gpgsign=false"] + list(args), cwd=here, env=env, capture_output=True, text=True, check=True).stdout.strip()


def repo():
    """A temp repo: origin/main with commits a, b, c; origin/production at a; a side commit x that is not on main."""
    here = tempfile.mkdtemp(prefix="promote-")
    git(here, "init", "-q", "-b", "main")
    shas = {}
    os.makedirs(os.path.join(here, ".github", "workflows"))
    open(os.path.join(here, ".github", "workflows", "regression.yml"), "w").write(open(os.path.join(root, ".github", "workflows", "regression.yml")).read())
    for name in ("a", "b", "c"):
        open(os.path.join(here, name), "w").write(name)
        git(here, "add", "-A")
        git(here, "commit", "-qm", name)
        shas[name] = git(here, "rev-parse", "HEAD")
    git(here, "branch", "side", shas["a"])
    git(here, "checkout", "-q", "side")
    open(os.path.join(here, "x"), "w").write("x")
    git(here, "add", "-A")
    git(here, "commit", "-qm", "x")
    shas["x"] = git(here, "rev-parse", "HEAD")
    git(here, "checkout", "-q", "main")
    git(here, "update-ref", "refs/remotes/origin/main", shas["c"])
    git(here, "update-ref", "refs/remotes/origin/production", shas["a"])
    return here, shas


def fake_gh(runs, state=None):
    """A gh on PATH: `gh run list --workflow W` prints runs[W]; `gh api ...` prints state[path] (JSON) or nothing."""
    folder = tempfile.mkdtemp(prefix="promote-gh-")
    with open(os.path.join(folder, "data.json"), "w") as out:
        json.dump({"runs": runs, "api": state or {}}, out)
    with open(os.path.join(folder, "gh"), "w") as out:
        out.write('#!/usr/bin/env python3\nimport json, os, sys\nd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")))\n'
                  'a = sys.argv[1:]\nif a[:2] == ["run", "list"]:\n    w = a[a.index("--workflow") + 1]\n    k = "merge_group:" + w if "--event" in a and a[a.index("--event") + 1] == "merge_group" else w\n    print(json.dumps(d["runs"].get(k, [])))\n'
                  'elif a[:2] == ["workflow", "run"]:\n    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "calls.log"), "a").write(" ".join(a) + "\\n")\n'
                  'elif a[:1] == ["api"]:\n    v = d["api"].get(a[1])\n    print(json.dumps(v) if v is not None else "", end="")\n    sys.exit(0 if v is not None else 1)\nelse:\n    sys.exit(1)\n')
    os.chmod(os.path.join(folder, "gh"), 0o755)
    return dict(os.environ, PATH=folder + os.pathsep + os.environ["PATH"])


def run(here, env, *args):
    done = subprocess.run([sys.executable, PROMOTE] + list(args), cwd=here, env=env, capture_output=True, text=True, timeout=60)
    return done.returncode, done.stdout + done.stderr


def one(sha, workflow="regression.yml", status="completed", conclusion="success", rid=11):
    return {"databaseId": rid, "headSha": sha, "status": status, "conclusion": conclusion, "attempt": 1, "createdAt": "2026-11-28T10:00:%02dZ" % (rid % 60)}


def ex(sha):
    """The two runs the gate also reads: a green merge-queue quick-checks run of SHA, and a green daily owner-cases run one hour old (computed now, UTC)."""
    import datetime
    hour = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"merge_group:quick-checks.yml": [one(sha, rid=13)], "owner-cases-daily.yml": [dict(one(sha, rid=14), createdAt=hour)]}


GREEN = "RESULT 2 passed (0 reused), 0 known, 0 failed, 0 unproven @ "


def case_ok():
    here, s = repo()
    env = fake_gh({"regression.yml": [one(s["b"])], "quick-checks.yml": [one(s["b"], rid=12)], **ex(s["b"])})
    rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["b"])
    check(rc == 0 and "PROMOTE_OK" in out, "a main commit with a green full run, a green quick-checks run and a green skips run is promoted (ok): %s" % out.strip()[:80])
    rc, out = run(here, env, "message", s["b"], "--skips-result", GREEN + s["b"])
    check(s["b"] in out and "run 11" in out and "RESULT 2 passed" in out, "the record keeps the commit, the run and the skips RESULT line (ok)")


def case_red():
    here, s = repo()
    for status, conclusion, code in (("completed", "failure", "PROMOTE_RED"), ("in_progress", "", "PROMOTE_PENDING")):
        env = fake_gh({"regression.yml": [one(s["b"], status=status, conclusion=conclusion)], "quick-checks.yml": [one(s["b"])], **ex(s["b"])})
        rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["b"])
        check(rc == 2 and "REFUSED (%s)" % code in out and s["b"][:12] in out and "Fix:" in out, "a %s full run refuses with %s (red)" % (status, code))
    env = fake_gh({"regression.yml": [], "quick-checks.yml": [one(s["b"])], **ex(s["b"])})
    rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["b"])
    check(rc == 2 and "PROMOTE_MISSING" in out, "no full run for the commit refuses with PROMOTE_MISSING (red)")
    env = fake_gh({"regression.yml": [one(s["b"], rid=5), one(s["b"], status="in_progress", conclusion="", rid=9)], "quick-checks.yml": [one(s["b"])], **ex(s["b"])})
    rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["b"])
    check(rc == 2 and "PROMOTE_PENDING" in out, "an in-progress rerun of the same commit is PENDING, never the older green run (red)")
    env = fake_gh({"regression.yml": [one(s["b"])], "quick-checks.yml": [], **ex(s["b"])})
    rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["b"])
    check(rc == 2 and "PROMOTE_MISSING" in out and "quick-checks" in out, "a commit with no quick-checks push run refuses with PROMOTE_MISSING (red)")
    case_pin()


def case_pin():
    here, s = repo()
    open(os.path.join(here, ".github", "workflows", "regression.yml"), "a").write("# weakened\n")
    git(here, "add", "-A")
    git(here, "commit", "-qm", "weaken the full run")
    w = git(here, "rev-parse", "HEAD")
    git(here, "update-ref", "refs/remotes/origin/main", w)
    env = fake_gh({"regression.yml": [one(w)], "quick-checks.yml": [one(w)], **ex(w)})
    rc, out = run(here, env, "gate", w, "--skips-result", GREEN + w)
    check(rc == 2 and "PROMOTE_RED" in out and "pinned" in out, "a regression.yml that is not the pinned text refuses even with a green run (red)")


def case_skips():
    here, s = repo()
    env = fake_gh({"regression.yml": [one(s["b"])], "quick-checks.yml": [one(s["b"])], **ex(s["b"])})
    rc, out = run(here, env, "gate", s["b"])
    check(rc == 2 and "PROMOTE_SKIPS_MISSING" in out and "regression.py run --ids" in out, "no skips RESULT refuses with PROMOTE_SKIPS_MISSING and names the command (skips)")
    rc, out = run(here, env, "gate", s["b"], "--skips-result", "RESULT 1 passed (0 reused), 0 known, 1 failed, 0 unproven @ " + s["b"])
    check(rc == 2 and "PROMOTE_SKIPS_RED" in out, "a failed skips row refuses with PROMOTE_SKIPS_RED (skips)")


def case_notmain():
    here, s = repo()
    env = fake_gh({"regression.yml": [one(s["x"])], "quick-checks.yml": [one(s["x"])]})
    rc, out = run(here, env, "gate", s["x"], "--skips-result", GREEN + s["x"])
    check(rc == 2 and "PROMOTE_NOT_MAIN" in out, "a commit that is not on main (a cherry-pick) refuses with PROMOTE_NOT_MAIN (notmain)")
    git(here, "update-ref", "refs/remotes/origin/production", s["x"])
    env = fake_gh({"regression.yml": [one(s["c"])], "quick-checks.yml": [one(s["c"])]})
    rc, out = run(here, env, "gate", s["c"], "--skips-result", GREEN + s["c"])
    check(rc == 2 and "PROMOTE_NOT_MAIN" in out, "a direct commit on production (not an ancestor of the commit) refuses with PROMOTE_NOT_MAIN (notmain)")


def case_mismatch():
    here, s = repo()
    env = fake_gh({"regression.yml": [one(s["a"], rid=21)], "quick-checks.yml": [one(s["b"])], **ex(s["b"])})
    rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["b"], "--run", "21")
    check(rc == 2 and "PROMOTE_SHA_MISMATCH" in out, "a run of one commit and a promotion of another refuses with PROMOTE_SHA_MISMATCH (mismatch)")
    env = fake_gh({"regression.yml": [one(s["b"])], "quick-checks.yml": [one(s["b"])], **ex(s["b"])})
    rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["a"])
    check(rc == 2 and "PROMOTE_SHA_MISMATCH" in out, "a skips RESULT for another commit refuses with PROMOTE_SHA_MISMATCH (mismatch)")


def case_start():
    here, s = repo()
    os.makedirs(os.path.join(here, ".loop"))
    open(os.path.join(here, ".loop", "regression-skips.tsv"), "w").write("# id\treason\ns1\tmacOS only\n")
    result = "RESULT 1 passed (0 reused), 0 known, 0 failed, 0 unproven"
    for limit, started in ((2, True), (99, False)):
        open(os.path.join(here, ".loop", "config.json"), "w").write(json.dumps({"promote_after_goals": limit}))
        env = fake_gh({})
        log = os.path.join(env["PATH"].split(os.pathsep)[0], "calls.log")
        rc, out = run(here, env, "start", "--skips-cmd", "echo " + result)
        calls = open(log).read().splitlines() if os.path.exists(log) else []
        if started:
            want = "workflow run promote.yml -f sha=%s -f skips_result=%s @ %s" % (s["c"], result, s["c"])
            check(rc == 0 and calls == [want] and "PROMOTION_STARTED" in out, "when due the watcher's start runs the skips rows and dispatches promote.yml with the sha and the RESULT line @ sha, nothing else (start): %s" % calls)
        else:
            check(rc == 0 and calls == [] and "not due" in out, "when not due nothing is dispatched (start)")
        check(git(here, "rev-parse", "origin/production") == s["a"], "start moved nothing: production is where it was (start)")
    open(os.path.join(here, ".loop", "config.json"), "w").write(json.dumps({"promote_after_goals": 1}))
    env = fake_gh({})
    log = os.path.join(env["PATH"].split(os.pathsep)[0], "calls.log")
    git(here, "update-ref", "refs/remotes/origin/main", s["b"])
    rc, out = run(here, env, "start", "--skips-cmd", "echo " + result)
    check(rc == 2 and "not origin/main" in out and not os.path.exists(log), "a checkout that is not origin/main dispatches nothing (start)")
    git(here, "update-ref", "refs/remotes/origin/main", s["c"])
    rc, out = run(here, env, "start", "--skips-cmd", "false")
    check(rc == 2 and "exited 1" in out and not os.path.exists(log), "a failing skips run dispatches nothing (start)")


def case_health():
    here = root
    env = fake_gh({}, {})
    done = subprocess.run([sys.executable, SETTINGS, "health"], cwd=here, env=env, capture_output=True, text=True, timeout=60)
    out = done.stdout
    names = ("main-required-check", "main-merge-queue", "production-no-push", "production-environment", "promote-tag-ruleset")
    check(done.returncode == 1 and all("MISSING " + n in out for n in names), "health names EVERY missing setting and exits 1 (health)")
    text = open(os.path.join(root, ".github", "workflows", "quick-checks.yml")).read()
    check("name: quick-checks" in text and "\n  quick-checks:\n" in text, "the workflow and the job are both named quick-checks (health)")


def case_cover():
    sys.path.insert(0, os.path.join(skills, "workflow-delivery", "scripts"))
    sys.dont_write_bytecode = True
    import cover
    check(os.path.getsize(os.path.join(skills, "workflow-delivery", "scripts", "cover.py")) < 20480, "cover.py stays under the 20480-byte script limit (cover)")
    for contexts, want in (({"affected": cover.APP, "small": cover.APP}, ""), ({"quick-checks": cover.APP}, ""), ({"quick-checks": 1}, "RULE"), ({"affected": cover.APP}, "RULE")):
        rules = json.dumps([{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": k, "integration_id": v} for k, v in contexts.items()]}}])
        cover.sh = lambda argv, cwd=None, env=None, _r=rules: (0, _r)
        check(cover.ruleset(root) == want, "ruleset %s -> %r (cover)" % (sorted(contexts.items()), want))


def case_openissue():
    """A green full run of the exact sha promotes while an open main-red issue exists: promotion reads run status only, never issues (the hold step was removed by task 16 goal 1)."""
    here, s = repo()
    env = fake_gh({"regression.yml": [one(s["b"])], "quick-checks.yml": [one(s["b"], rid=12)], **ex(s["b"])})
    folder = env["PATH"].split(os.pathsep)[0]
    script = open(os.path.join(folder, "gh")).read()
    marker = 'elif a[:1] == ["api"]:'
    assert marker in script
    script = script.replace(marker, 'elif a[:1] == ["issue"]:\n    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "calls.log"), "a").write(" ".join(a) + "\\n")\n'
                            '    print(json.dumps([{"number": 12, "title": "main red", "labels": [{"name": "main-red"}]}]))\n' + marker, 1)
    open(os.path.join(folder, "gh"), "w").write(script)
    rc, out = run(here, env, "gate", s["b"], "--skips-result", GREEN + s["b"])
    check(rc == 0 and "PROMOTE_OK" in out, "a green full run of the exact sha promotes while an open main-red issue exists (openissue): %s" % out.strip()[:80])
    log = os.path.join(folder, "calls.log")
    check(not os.path.exists(log) or "issue" not in open(log).read(), "the promotion makes no gh issue call at all: it reads run status only (openissue)")
    # negative control (finding 14, C692): the same fake gh does log an issue call when one is made, so the check above can fail
    subprocess.run(["gh", "issue", "list", "--label", "main-red"], cwd=here, env=env, capture_output=True)
    check(os.path.exists(log) and "issue list" in open(log).read(), "negative control: an issue call through the same fake gh is logged (openissue)")


CASES = {"ok": case_ok, "red": case_red, "skips": case_skips, "notmain": case_notmain, "mismatch": case_mismatch, "health": case_health, "cover": case_cover, "start": case_start, "openissue": case_openissue}
if len(sys.argv) < 2 or sys.argv[1] not in CASES:
    print("usage: test-promote.py %s" % "|".join(CASES))
    sys.exit(2)
CASES[sys.argv[1]]()
print("ALL PASS" if not failed else "FAILED: %d" % len(failed))
sys.exit(1 if failed else 0)
