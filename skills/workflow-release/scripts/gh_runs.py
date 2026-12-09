#!/usr/bin/env python3
"""Read-only lists of GitHub Actions runs, for the promotion gate (owner RLS-5 case 1) and, later, the case status report.

Two functions, each taking REPO ("" for the current repository). They only call `gh run list` (never a gh write, never a download), return plain data,
print nothing and refuse nothing: the caller decides what a missing, pending or red run means.

  queue_runs(sha, repo)   the merge-queue (merge_group) runs of quick-checks.yml whose head commit is SHA; None when gh fails or prints no JSON
  daily_runs(repo)        the latest runs of owner-cases-daily.yml on main; None when gh fails or prints no JSON"""
import json
import subprocess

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
