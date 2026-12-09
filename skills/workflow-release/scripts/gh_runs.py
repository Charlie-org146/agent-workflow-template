#!/usr/bin/env python3
"""Read-only reads of GitHub Actions runs, for the promotion gate (owner RLS-5 case 1) and the daily owner-case results (the case status, the confidence figures).

Each function takes REPO ("" for the current repository). They never make a gh write; the only download is one results artifact of the daily run.
queue_runs and daily_runs only list runs, return plain data, print nothing and refuse nothing: the caller decides what a missing, pending or red run means.

  queue_runs(sha, repo)   the merge-queue (merge_group) runs of quick-checks.yml whose head commit is SHA; None when gh fails or prints no JSON
  daily_runs(repo)        the latest runs of owner-cases-daily.yml on main; None when gh fails or prints no JSON
  daily_results(repo)     the newest daily run that ended success or failure: (its start as a UTC datetime, [(row id, state), ...]) read from its results-*
                          artifacts; None when no run has ended; RuntimeError (one line) when gh cannot list, the download fails or a line cannot be read"""
import datetime
import json
import os
import subprocess
import tempfile
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")

FIELDS = "databaseId,headSha,status,conclusion,attempt,createdAt,workflowName"


def listing(*argv):
    """The JSON list `gh run list ARGV` prints, or None."""
    try:
        done = subprocess.run(["gh", "run", "list", *argv], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        got = json.loads(done.stdout) if not done.returncode else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None
    return got if isinstance(got, list) else None


def queue_runs(sha, repo):
    """The merge-queue quick-checks runs of exactly SHA, or None."""
    got = listing("--workflow", "quick-checks.yml", "--event", "merge_group", "--limit", "100", "--json", FIELDS, *(["--repo", repo] if repo else []))
    return None if got is None else [r for r in got if isinstance(r, dict) and r.get("headSha") == sha]


def daily_runs(repo):
    """The latest owner-cases-daily.yml runs on main, or None."""
    return listing("--workflow", "owner-cases-daily.yml", "--branch", "main", "--limit", "20", "--json", FIELDS, *(["--repo", repo] if repo else []))


def daily_results(repo):
    """The newest daily run that ended success or failure, with its result lines; see the module docstring."""
    got = daily_runs(repo)
    if got is None:
        raise RuntimeError("gh could not list the owner-cases-daily.yml runs on main")
    ended = sorted((r for r in got if isinstance(r, dict) and r.get("conclusion") in ("success", "failure")), key=lambda r: str(r.get("createdAt", "")))
    if not ended:
        return None
    run = ended[-1]
    try:
        made = datetime.datetime.strptime(run.get("createdAt", ""), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        raise RuntimeError("the newest daily run %s has no readable createdAt" % run.get("databaseId"))
    lines = []
    with tempfile.TemporaryDirectory() as tmp:
        try:
            done = subprocess.run(["gh", "run", "download", str(run.get("databaseId")), "-p", "results-*", "-D", tmp, *(["--repo", repo] if repo else [])],
                                  capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
        except (OSError, subprocess.TimeoutExpired) as err:
            raise RuntimeError("gh run download of the daily run %s failed: %s" % (run.get("databaseId"), err))
        if done.returncode:
            raise RuntimeError("gh run download of the daily run %s exited %d: %s" % (run.get("databaseId"), done.returncode, (done.stderr.strip().splitlines() or [""])[0]))
        for folder, _, names in os.walk(tmp):
            for name in names:
                with open(os.path.join(folder, name), encoding="utf-8") as table:
                    for text in table.read().splitlines():
                        if text[:1] == "#" or not text.strip():
                            continue
                        cells = text.split("\t")
                        if len(cells) < 2:
                            raise RuntimeError("a line of %s in the daily run cannot be read: %r" % (name, text[:60]))
                        lines.append((cells[0], cells[1]))
    return made, lines
