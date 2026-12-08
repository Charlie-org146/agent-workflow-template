#!/usr/bin/env python3
# windows: ok
"""Helper for the older toys (v120-merge-gap-fresh-reader-2): the merge gate wants a fresh-reader record for the goal's head, and the cut wants a
gap list for the base. A toy that merges or cuts calls this first; it changes no assertion of the toy and no gate.

usage: gapfix.py record SLUG --root REPO --runs RUNS [--branch NAME] [--base origin/main]   prints the new head (the gap file is committed, and pushed with --branch)
       gapfix.py list --root REPO --runs RUNS [--base origin/main]                          makes the gap list the cut checks
       gapfix.py release ARGS...                                                            release.py ARGS in the current repo; a `cut` makes the gap list first"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

GAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "workflow-delivery", "scripts", "gaps.py")
ID = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"]


def git(repo, *args):
    return subprocess.run(["git"] + ID + list(args), cwd=repo, capture_output=True, text=True)


def gaps(*args):
    done = subprocess.run([sys.executable, GAPS] + list(args), capture_output=True, text=True)
    if done.returncode:
        raise SystemExit("gapfix: gaps.py %s refused: %s%s" % (args[0], done.stdout, done.stderr))
    return done.stdout


def record(repo, runs, slug, branch="", base="origin/main"):
    """A reader reply (`GAPS: none`) recorded at the branch head, its gap file committed (and pushed when a branch is named); the new head."""
    reply = os.path.join(tempfile.mkdtemp(prefix="gapfix-"), "reply.txt")
    with open(reply, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("GAPS: none\nVERDICT: READ\n")
    gaps("record", slug, "--file", reply, "--root", repo, "--runs", runs, "--base", base)
    git(repo, "add", "-A", ".loop/gaps")
    git(repo, "commit", "-q", "-m", "gaps")
    branch and git(repo, "push", "-q", "origin", branch)
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def make_list(repo, runs, base="origin/main"):
    return gaps("list", "--root", repo, "--runs", runs, "--base", base)


def release(args):
    """release.py ARGS in the current repo; a `cut` first makes the gap list for the base, as the owner's `gaps.py list` would."""
    repo = git(os.getcwd(), "rev-parse", "--show-toplevel").stdout.strip()
    runs = os.path.join(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip(), "loop", "runs")
    name = "main"
    try:
        name = json.load(open(os.path.join(repo, ".loop", "config.json"))).get("base", "main")
    except (OSError, ValueError):
        pass
    base = "origin/" + name if git(repo, "rev-parse", "--verify", "--quiet", "origin/" + name).returncode == 0 else name
    args and args[0] == "cut" and make_list(repo, runs, base)
    return subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "workflow-release", "scripts", "release.py")] + list(args)).returncode


if __name__ == "__main__":
    if sys.argv[1:2] == ["release"]:
        sys.exit(release(sys.argv[2:]))
    ap = argparse.ArgumentParser(prog="gapfix.py")
    ap.add_argument("cmd", choices=["record", "list"])
    ap.add_argument("slug", nargs="?", default="")
    ap.add_argument("--root", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--branch", default="")
    ap.add_argument("--base", default="origin/main")
    a = ap.parse_args()
    print(record(a.root, a.runs, a.slug, a.branch, a.base) if a.cmd == "record" else make_list(a.root, a.runs, a.base))
