#!/usr/bin/env python3
"""Task 16 goal 1: the promotion gate. Production moves only to an exact main commit that went through the merge queue green while the daily
owner cases are green.

usage: promote.py gate SHA [--repo O/R]                             print PROMOTE_OK or REFUSED (PROMOTE_*), exit 2
       promote.py message SHA [--repo O/R]                          the annotated tag text promote-<sha12>: the commit and the merge-queue run the gate judged
       promote.py log [--repo O/R]                                  the recorded promotions (the promote-* tags)
       promote.py due                                               PROMOTE_DUE when main is promote_after_goals merges ahead of production
       promote.py start [--dry]                                     when due: dispatch promote.yml with the sha (the watcher's start)
       promote.py bootstrap [--yes]                                 cut production from main's head (the OWNER's step; --yes pushes it)

The gate checks, in order: the commit is on main; its merge-queue quick-checks run passed (owner RLS-5 case 1); the daily owner cases (owner-cases-daily.yml)
passed within 48 hours. A red, pending or missing run all refuse. Codes: PROMOTE_RED, PROMOTE_PENDING, PROMOTE_MISSING (the merge-queue run or the daily run),
PROMOTE_NOT_MAIN. The full run, the quick-checks push run, the skips RESULT and the full-run pin are set aside (owner C4920; console C5007, C5125); gate and
message still accept --skips-result and do not read it. Every run is read by gh (a fake gh on PATH in the rows); nothing here pushes production: promote.yml
does, fast-forward only."""
import argparse
import json
import os
import subprocess
import sys

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
MAIN, PROD = "main", "production"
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


def lineage(sha):
    rc, _ = sh("git", "cat-file", "-e", sha + "^{commit}")
    if rc or sh("git", "merge-base", "--is-ancestor", sha, "origin/" + MAIN)[0]:
        return refuse("PROMOTE_NOT_MAIN", "the commit is not on main", sha, "promote a commit that main reached by a merge (no cherry-pick, no direct commit)")
    rc, head = sh("git", "rev-parse", "--verify", "-q", "origin/" + PROD)
    if not rc and head and sh("git", "merge-base", "--is-ancestor", head, sha)[0]:
        return refuse("PROMOTE_NOT_MAIN", "production has a commit that is not under this one", sha, "production must fast-forward: no direct commit to production")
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


def daily_verdict(repo, now, sha):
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
        return refuse("PROMOTE_MISSING", "the daily owner cases (owner-cases-daily.yml) have no run on main within 48 hours", sha, "run owner-cases-daily.yml on main, then promote again")
    if last.get("conclusion") != "success":
        return refuse("PROMOTE_RED", "the daily owner cases run %s ended %s" % (last.get("databaseId"), last.get("conclusion")), sha, "fix the failing owner case on main, then promote again")
    return None


def gate(sha, repo):
    import datetime
    sha = sha.strip()
    now = datetime.datetime.now(datetime.timezone.utc)
    for step in (lambda: lineage(sha), lambda: queue_verdict(sha, repo), lambda: daily_verdict(repo, now, sha)):
        why = step()
        if why:
            return why
    return 0


def message(sha, repo):
    """The tag text: the commit and the newest green merge-queue run of it, the run the gate judged."""
    got = sorted((r for r in (gh_runs.queue_runs(sha, repo) or []) if r.get("conclusion") == "success"), key=lambda r: (r.get("createdAt", ""), r.get("attempt", 0)))
    return "commit %s\nmerge-queue run %s" % (sha, got[-1].get("databaseId") if got else "unknown")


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


def start(dry):
    """The watcher's start: when due, dispatch promote.yml with main's head (promote.yml pushes; this never does)."""
    said = due()
    if not said.startswith("PROMOTE_DUE"):
        print(said)
        return 0
    rc, sha = sh("git", "rev-parse", "origin/" + MAIN)
    rc, here = sh("git", "rev-parse", "HEAD")
    rc, dirty = sh("git", "status", "--porcelain", "--untracked-files=no")
    if here != sha or dirty:  # the watcher starts only from a clean checkout of the commit it names
        print("PROMOTE_NOT_STARTED: this checkout is %s, not origin/main %s (or has changes); start from a clean checkout of main" % (here[:12], sha[:12]))
        return 2
    rc, busy = sh("gh", "run", "list", "--workflow", "promote.yml", "--limit", "20", "--json", "status")
    if '"in_progress"' in busy.replace(" ", "") or '"queued"' in busy.replace(" ", ""):
        print("PROMOTE_NOT_STARTED: a promotion is already running")
        return 0
    if dry:
        print("DRY: would dispatch promote.yml for %s" % sha[:12])
        return 0
    rc, _ = sh("gh", "workflow", "run", "promote.yml", "-f", "sha=" + sha)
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
        item.add_argument("--skips-result", default="")  # accepted and not read (console C5007): owner case RLS-5 c1 passes it
        item.add_argument("--repo", default="")
    item = sub.add_parser("log")
    item.add_argument("--repo", default="")
    sub.add_parser("due")
    item = sub.add_parser("start")
    item.add_argument("--dry", action="store_true")
    item = sub.add_parser("bootstrap")
    item.add_argument("--yes", action="store_true")
    args = top.parse_args(argv)
    if args.cmd == "gate":
        code = gate(args.sha, args.repo)
        code or print("PROMOTE_OK %s" % args.sha)
        return code
    if args.cmd == "message":
        print(message(args.sha, args.repo))
        return 0
    if args.cmd == "start":
        return start(args.dry)
    if args.cmd == "due":
        print(due())
        return 0
    return {"log": lambda: log(args.repo), "bootstrap": lambda: bootstrap(args.yes)}[args.cmd]()


if __name__ == "__main__":
    sys.exit(main())
