#!/usr/bin/env python3
"""Task 16 goal 1: the promotion gate. Production moves only to an exact main commit that has a green full run on GitHub and a green local run
of the skips rows.

usage: promote.py gate SHA --skips-result "RESULT <counts> @ SHA" [--run ID] [--repo O/R]   print PROMOTE_OK or REFUSED (PROMOTE_*), exit 2
       promote.py message SHA --skips-result LINE                   the annotated tag text promote-<sha12>: the commit, the run, the skips RESULT line
       promote.py log [--repo O/R]                                  the recorded promotions (the promote-* tags)
       promote.py due                                               PROMOTE_DUE when main is promote_after_goals merges ahead of production
       promote.py start [--skips-cmd CMD] [--dry]                   when due: run the skips rows here, then dispatch promote.yml (the watcher's start)
       promote.py bootstrap [--yes]                                 cut production from main's head (the OWNER's step; --yes pushes it)

The gate checks, in order: the commit is on main; its merge-queue quick-checks run passed; the daily owner cases (owner-cases-daily.yml) passed within 48 hours;
the pinned full-run workflow; the skips RESULT; the full run and the quick-checks push run of that exact commit. A red, pending or missing run all refuse.
Codes: PROMOTE_RED, PROMOTE_PENDING, PROMOTE_MISSING (the merge-queue run, the daily run, the full run, or the quick-checks run, of that exact commit), PROMOTE_SKIPS_RED,
PROMOTE_SKIPS_MISSING, PROMOTE_NOT_MAIN, PROMOTE_SHA_MISMATCH. The skips RESULT is attested by whoever dispatches the promotion; nothing signs it.
Every run is read by gh (a fake gh on PATH in the rows); nothing here pushes production: promote.yml does, fast-forward only."""
import argparse
import json
import os
import re
import subprocess
import sys

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
FULL, QUICK = "regression.yml", "quick-checks.yml"  # the workflow files whose push runs on main prove a commit
MAIN, PROD = "main", "production"
SHA = [""]  # the commit the gate is judging, for the refusals that are not about one commit's run
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gh_runs  # noqa: E402  (the read-only run lists, next to this script)


def sh(*argv, cwd=None):
    try:
        done = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        return done.returncode, done.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return 124, ""


def refuse(code, what, sha, fix):
    print("REFUSED (%s): %s for %s. Nothing promoted. Fix: %s" % (code, what, sha[:12], fix), file=sys.stderr)
    return 2


def runs_of(workflow, repo):
    rc, out = sh("gh", "run", "list", "--workflow", workflow, "--event", "push", "--branch", MAIN, "--limit", "100", "--json",
                 "databaseId,headSha,status,conclusion,attempt,createdAt,workflowName", *(["--repo", repo] if repo else []))
    try:
        got = json.loads(out) if not rc else None
    except ValueError:
        got = None
    return got


def verdict(workflow, label, sha, repo, run_id):
    """None when the newest push run on main for exactly this commit passed, else the refusal text."""
    got = runs_of(workflow, repo)
    if got is None:
        return refuse("PROMOTE_MISSING", "gh could not list the %s runs" % label, sha, "check gh is signed in, then promote again")
    if run_id and any(str(r.get("databaseId")) == str(run_id) and not str(r.get("headSha", "")).startswith(sha[:7]) for r in got):
        return refuse("PROMOTE_SHA_MISMATCH", "run %s is a run of another commit" % run_id, sha, "name the run of %s, or promote the commit that run tested" % sha[:12])
    mine = sorted((r for r in got if r.get("headSha") == sha), key=lambda r: (r.get("createdAt", ""), r.get("attempt", 0)))
    if not mine:
        return refuse("PROMOTE_MISSING", "no %s push run on main" % label, sha, "wait for the push run of this commit, or promote a commit that has one")
    last = mine[-1]
    if last.get("status") != "completed":
        return refuse("PROMOTE_PENDING", "the %s run %s is %s" % (label, last.get("databaseId"), last.get("status")), sha, "retry when the run ends")
    if last.get("conclusion") != "success":
        return refuse("PROMOTE_RED", "the %s run %s ended %s" % (label, last.get("databaseId"), last.get("conclusion")), sha, "fix main forward, then promote a green commit")
    return None


def skips_verdict(line, sha):
    skips_cmd = "python3 skills/workflow-regression/scripts/regression.py run --ids <the rows of .loop/regression-skips.tsv>"
    found = re.match(r"^RESULT (.*) @ ([0-9a-f]{7,40})$", (line or "").strip())
    if not found:
        return refuse("PROMOTE_SKIPS_MISSING", "no skips RESULT line (RESULT <counts> @ <sha>)", sha, "run %s, then pass its RESULT line with ' @ %s'" % (skips_cmd, sha[:12]))
    if not sha.startswith(found.group(2)) and not found.group(2).startswith(sha):
        return refuse("PROMOTE_SHA_MISMATCH", "the skips RESULT is for %s" % found.group(2)[:12], sha, "run the skips rows on %s and pass that line" % sha[:12])
    count = lambda word: sum(int(n) for n in re.findall(r"(\d+) %s" % word, found.group(1)))
    if count("failed") or count("unproven") or not re.search(r"\d+ passed", found.group(1)):
        return refuse("PROMOTE_SKIPS_RED", "the skips run shows %s" % found.group(1), sha, "fix the skips rows, run them again on %s, then promote" % sha[:12])
    return None


def lineage(sha):
    rc, _ = sh("git", "cat-file", "-e", sha + "^{commit}")
    if rc or sh("git", "merge-base", "--is-ancestor", sha, "origin/" + MAIN)[0]:
        return refuse("PROMOTE_NOT_MAIN", "the commit is not on main", sha, "promote a commit that main reached by a merge (no cherry-pick, no direct commit)")
    rc, head = sh("git", "rev-parse", "--verify", "-q", "origin/" + PROD)
    if not rc and head and sh("git", "merge-base", "--is-ancestor", head, sha)[0]:
        return refuse("PROMOTE_NOT_MAIN", "production has a commit that is not under this one", sha, "production must fast-forward: no direct commit to production")
    return None


def pin_verdict(sha):
    """The full-run workflow at this commit must be the pinned text (FULL_RUN_SHA): a pull request cannot weaken what a green full run covers."""
    import hashlib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import promote_settings
    rc, text = sh("git", "show", "%s:.github/workflows/regression.yml" % sha)
    if rc or not promote_settings.FULL_RUN_SHA or hashlib.sha1(text.strip().replace("\r\n", "\n").encode()).hexdigest() != promote_settings.FULL_RUN_SHA:
        return refuse("PROMOTE_RED", "regression.yml at the commit is not the pinned full-run workflow (FULL_RUN_SHA)", sha, "regenerate it with regression.py workflow and update FULL_RUN_SHA in review")
    return None


def queue_verdict(sha, repo):
    """The merge-queue (merge_group) quick-checks run of exactly this commit must have passed: red, pending and missing all refuse (owner RLS-5 case 1)."""
    got = gh_runs.queue_runs(sha, repo)
    fix = "wait for the merge queue's run of this commit, or promote a commit that went through the queue"
    if got is None:
        return refuse("PROMOTE_MISSING", "gh could not list the merge-queue quick-checks runs", sha, "check gh is signed in, then promote again")
    if not got:
        return refuse("PROMOTE_MISSING", "no merge-queue quick-checks run (merge_group) for this commit: missing", sha, fix)
    last = sorted(got, key=lambda r: (r.get("createdAt", ""), r.get("attempt", 0)))[-1]
    if last.get("status") != "completed":
        return refuse("PROMOTE_PENDING", "the merge-queue quick-checks run %s is %s" % (last.get("databaseId"), last.get("status")), sha, "retry when the run ends")
    if last.get("conclusion") != "success":
        return refuse("PROMOTE_RED", "the merge-queue quick-checks run %s ended %s" % (last.get("databaseId"), last.get("conclusion")), sha, "fix main forward, then promote a green commit")
    return None


def daily_verdict(repo, now):
    """The newest completed daily owner-cases run on main must be a success and at most 48 hours old; a newer run still going counts for nothing."""
    import datetime
    got = gh_runs.daily_runs(repo)
    done = sorted((r for r in (got or []) if r.get("status") == "completed"), key=lambda r: (r.get("createdAt", ""), r.get("attempt", 0)))
    last = done[-1] if done else None
    try:
        made = datetime.datetime.strptime(last.get("createdAt", ""), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc) if last else None
    except ValueError:
        made = None
    if made is None or now - made > datetime.timedelta(hours=48):
        return refuse("PROMOTE_MISSING", "the daily owner cases (owner-cases-daily.yml) have no run on main within 48 hours", sha_of(), "run owner-cases-daily.yml on main, then promote again")
    if last.get("conclusion") != "success":
        return refuse("PROMOTE_RED", "the daily owner cases run %s ended %s" % (last.get("databaseId"), last.get("conclusion")), sha_of(), "fix the failing owner case on main, then promote again")
    return None


def sha_of():
    return SHA[0]


def gate(sha, skips, repo, run_id):
    import datetime
    sha = sha.strip()
    SHA[0] = sha
    now = datetime.datetime.now(datetime.timezone.utc)
    for step in (lambda: lineage(sha), lambda: queue_verdict(sha, repo), lambda: daily_verdict(repo, now), lambda: pin_verdict(sha), lambda: skips_verdict(skips, sha), lambda: verdict(FULL, "full", sha, repo, run_id),
                 lambda: verdict(QUICK, "quick-checks", sha, repo, "")):
        why = step()
        if why:
            return why
    return 0


def message(sha, skips, repo):
    got = [r for r in (runs_of(FULL, repo) or []) if r.get("headSha") == sha and r.get("conclusion") == "success"]
    run = got[-1].get("databaseId") if got else "unknown"
    return "commit %s\nrun %s\nskips %s" % (sha, run, (skips or "").strip())


def log(repo):
    rc, out = sh("git", "tag", "--list", "promote-*", "-n99", "--sort=creatordate")
    print(out or "no promotion recorded")
    return 0


def due():
    """The one-line answer: PROMOTE_DUE ... or not due ..."""
    try:
        goals = int(json.load(open(os.path.join(".loop", "config.json"))).get("promote_after_goals", 5))
    except (OSError, ValueError, TypeError):
        goals = 5
    rc, head = sh("git", "rev-parse", "--verify", "-q", "origin/" + PROD)
    if rc:
        return "not due: no production branch yet (the owner runs promote.py bootstrap)"
    rc, count = sh("git", "rev-list", "--first-parent", "--count", "origin/%s..origin/%s" % (PROD, MAIN))
    count = int(count or 0)
    return ("PROMOTE_DUE %d merges on main are not on production (limit %d)" if count >= goals else "not due: %d merges ahead (limit %d)") % (count, goals)


def start(skips_cmd, dry):
    """The watcher's start: when due, run the skips rows here, then dispatch promote.yml (promote.yml pushes; this never does)."""
    import shlex
    said = due()
    if not said.startswith("PROMOTE_DUE"):
        print(said)
        return 0
    rc, sha = sh("git", "rev-parse", "origin/" + MAIN)
    rc, here = sh("git", "rev-parse", "HEAD")
    rc, dirty = sh("git", "status", "--porcelain", "--untracked-files=no")
    if here != sha or dirty:  # the skips run must test the commit it names
        print("PROMOTE_NOT_STARTED: this checkout is %s, not origin/main %s (or has changes); run the skips rows on a clean checkout of main" % (here[:12], sha[:12]))
        return 2
    rc, busy = sh("gh", "run", "list", "--workflow", "promote.yml", "--limit", "20", "--json", "status")
    if '"in_progress"' in busy.replace(" ", "") or '"queued"' in busy.replace(" ", ""):
        print("PROMOTE_NOT_STARTED: a promotion is already running")
        return 0
    try:
        ids = ",".join(x.split("\t")[0] for x in open(os.path.join(".loop", "regression-skips.tsv")) if x[:1] not in ("#", "\n"))
    except OSError:
        ids = ""
    cmd = shlex.split(skips_cmd.replace("{ids}", ids)) if skips_cmd else [sys.executable, "skills/workflow-regression/scripts/regression.py", "run", "--ids", ids]
    if not ids and not skips_cmd:
        print("PROMOTE_NOT_STARTED: .loop/regression-skips.tsv lists no row to run")
        return 2
    # C1975: the runner starts a skip-list row only when its id is named here, so this run names them; it never sets CODEX_LIVE
    done = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, REGRESSION_RUN_SKIPPED=ids))
    if done.returncode:
        print("PROMOTE_NOT_STARTED: the skips run exited %d" % done.returncode)
        return 2
    result = ([x for x in done.stdout.splitlines() if x.startswith("RESULT ")] or [""])[-1]
    line = "%s @ %s" % (result, sha) if result else ""
    if dry or not line:
        print("%s: skips result %r for %s" % ("DRY" if dry else "PROMOTE_NOT_STARTED", line, sha[:12]))
        return 0 if dry else 2
    rc, _ = sh("gh", "workflow", "run", "promote.yml", "-f", "sha=" + sha, "-f", "skips_result=" + line)
    print("PROMOTION_STARTED %s" % sha if not rc else "PROMOTE_NOT_STARTED: gh could not dispatch promote.yml")
    return rc


def bootstrap(yes):
    rc, head = sh("git", "rev-parse", "origin/" + MAIN)
    cmd = ["git", "push", "origin", "%s:refs/heads/%s" % (head, PROD)]
    if not yes:
        print("the owner's step: %s   (run again with --yes to do it)" % " ".join(cmd))
        return 0
    done = subprocess.run(cmd)
    return done.returncode


def main(argv=None):
    top = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = top.add_subparsers(dest="cmd", required=True)
    for name in ("gate", "message"):
        item = sub.add_parser(name)
        item.add_argument("sha")
        item.add_argument("--skips-result", default="")
        item.add_argument("--run", default="")
        item.add_argument("--repo", default="")
    item = sub.add_parser("log")
    item.add_argument("--repo", default="")
    sub.add_parser("due")
    item = sub.add_parser("start")
    item.add_argument("--skips-cmd", default="")
    item.add_argument("--dry", action="store_true")
    item = sub.add_parser("bootstrap")
    item.add_argument("--yes", action="store_true")
    args = top.parse_args(argv)
    if args.cmd == "gate":
        code = gate(args.sha, args.skips_result, args.repo, args.run)
        code or print("PROMOTE_OK %s" % args.sha)
        return code
    if args.cmd == "message":
        print(message(args.sha, args.skips_result, args.repo))
        return 0
    if args.cmd == "start":
        return start(args.skips_cmd, args.dry)
    if args.cmd == "due":
        print(due())
        return 0
    return {"log": lambda: log(args.repo), "bootstrap": lambda: bootstrap(args.yes)}[args.cmd]()


if __name__ == "__main__":
    sys.exit(main())
