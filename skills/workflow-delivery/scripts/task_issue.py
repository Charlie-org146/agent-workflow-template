#!/usr/bin/env python3
"""task_issue.py open FILE --task N --title TITLE --owner-record ID [--repo OWNER/NAME]: open one task issue from the approved briefs file.

FILE is the briefs file (`## <repo>, milestone <v>` sections holding `### N. Title` tasks); only a `## Template, milestone <v>` section
opens here. Title is TITLE (the `### N. TITLE` heading is the selector), the body is the section's lines after that heading to the next
`## ` or `### ` line joined by LF, the milestone is the section's. It runs only on ONE owner-typed ledger row (`sessions.py owner-words
--from owner`) naming `task-N` and a sha256 of 16 or more hex digits of FILE: a console record, a `--from top` or delegated row,
or a row without either opens nothing. The row is trusted by its writer column alone (any process that can set the operation session
could write one). The same row also approves the starts of goals inside the brief once a later goal turns BRIEF_STARTS on.
Every check runs before any `gh` call and fails closed; every `gh` and `git` call has a 60-second timeout. One exact-title duplicate
check (any state, 1000 issues at most, sequential only). The issue may exist after a failed or killed create: look before a rerun.
Standard library only."""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import private  # noqa: E402
import task_lists  # noqa: E402
import task_record  # noqa: E402

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)
LIMIT = 200000
TIMEOUT = 60  # seconds, every gh and git call (a toy lowers it)


def no(why):
    sys.exit("REFUSED: %s" % why)


def run(*cmd):
    try:
        got = subprocess.run(list(cmd), capture_output=True, timeout=TIMEOUT)
    except (OSError, subprocess.SubprocessError) as error:
        no("%s failed: %s. Fix: repair it and run again (the issue may already exist: look first)" % (cmd[0], error))
    if got.returncode:
        no("%s exited %d. Fix: repair it and run again (the issue may already exist: look first)" % (" ".join(cmd[:3]), got.returncode))
    try:
        return got.stdout.decode("utf-8")
    except UnicodeError:
        no("%s printed bytes that are not UTF-8" % cmd[0])


def repo_of(url):
    got = re.fullmatch(r"(?:git@github\.com:|ssh://git@github\.com/|https://(?:[^/@]+@)?github\.com/)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?", url.strip())
    got or no("origin is not a github.com remote (%r)" % re.sub(r"//[^/@]*@", "//", url.strip())[:60])  # never print a credential
    return got.group(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("open")
    parser.add_argument("file")
    parser.add_argument("--task", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--owner-record", required=True)
    parser.add_argument("--repo", default="")
    args = parser.parse_args()
    args.open == "open" or no("the only command is open")
    re.fullmatch(r"[1-9][0-9]*", args.task) or no("--task is ASCII digits with no leading zero")
    (args.title.strip() == args.title and args.title and not re.search(r"[\x00-\x1f\x7f]", args.title)) or no("--title is empty or holds a control character")
    try:
        raw = open(args.file, "rb").read(LIMIT + 1)
    except OSError:
        no("the briefs file can't be read")
    len(raw) <= LIMIT or no("the briefs file is over %d bytes" % LIMIT)
    (not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw) or no("the briefs file has a BOM or a CR")
    try:
        text = raw.decode("utf-8")
        sha = hashlib.sha256(raw).hexdigest()
        sha.startswith("910836ef") and no("the superseded briefs copy (910836ef) is never opened here")
        milestone, body = task_lists.brief_section(text, args.task, args.title)
    except (UnicodeError, task_lists.Refused) as why:
        no(str(why))
    scan = private.scan(".", None, texts={"title": args.title, "body": body})  # the public-route scan, before any gh call; no list is never clean
    scan["state"] in ("clean", "off") or no("the private-name scan said %s on the title or body: %s. Fix: the owner removes the name from the brief; nothing was opened" % (scan["state"], "; ".join(scan["hits"]) or scan["note"]))
    top = run("git", "rev-parse", "--show-toplevel").strip()
    try:
        task_record.owner_row(top, args.owner_record, "task-" + args.task, sha)
    except task_record.Refused as why:
        no("%s. Fix: the owner's own typed row (--from owner) naming task-%s and the briefs sha256" % (why, args.task))
    repo = repo_of(run("git", "-C", top, "remote", "get-url", "origin"))
    (not args.repo or args.repo == repo) or no("--repo %s is not origin's %s" % (args.repo, repo))
    sys.stderr.write("REPO %s\n" % repo)
    titles = run("gh", "api", "repos/%s/milestones?state=all" % repo, "--paginate", "--jq", ".[].title").split("\n")
    milestone in titles or no("milestone %s does not exist in %s" % (milestone, repo))
    import json
    try:
        issues = json.loads(run("gh", "issue", "list", "-R", repo, "--state", "all", "--json", "title", "--limit", "1000"))
        have = [item["title"] for item in issues]
    except (ValueError, TypeError, KeyError):
        no("gh printed an issue list that is not JSON")
    len(have) < 1000 or no("1000 issues or more: the duplicate check cannot be complete (a hard limit)")
    args.title in have and no("an issue titled %r already exists (any state). Fix: look at it; nothing was opened" % args.title)
    temp = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False)
    try:
        temp.write(body)
        temp.close()
        out = run("gh", "issue", "create", "-R", repo, "--title", args.title, "--body-file", temp.name, "--milestone", milestone)
    finally:
        os.path.exists(temp.name) and os.remove(temp.name)
    url = out.strip().split("\n")[-1].strip()
    re.fullmatch(r"https://github\.com/%s/issues/[0-9]+" % re.escape(repo), url) or no("gh printed no issue URL for %s (the issue may exist)" % repo)
    print(url)
    sys.stderr.write("NOTE: the owner row %s also approves the starts of goals inside this brief once BRIEF_STARTS is turned on.\n" % args.owner_record)
    return 0


if __name__ == "__main__":
    sys.exit(main())
