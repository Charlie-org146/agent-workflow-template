#!/usr/bin/env python3
"""Marks on the system maps (task 18): the open pull requests (one read-only gh call), matched to boxes, scanned for private names, and
written into the published wiki copy only. python3 sysmarks.py marks [root] prints the slugs marked. Called by docs.py publish."""
import datetime
import json
import os
import re
import subprocess
import sys
os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)
import urllib.parse

import sections
import sysmap

FIELDS = "number,headRefName,isCrossRepository,url,files"
LIMIT = 300
GOAL = re.compile(r"^\.loop/goals/([a-z0-9-]+)\.md$")


class Down(Exception):
    """A read or scan that cannot be trusted: no marks, a NOTE."""


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")


def clean(text):
    return re.sub(r"[\x00-\x1f\x7f]|::", " ", str(text)).strip()[:120]


def run(cmd, timeout, cwd=None, env=None, text=None):
    try:
        done = subprocess.run(cmd, cwd=cwd, env=env, input=text, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as error:
        raise Down(type(error).__name__)
    return done


def tool():
    return (os.environ.get("LOOP_GH") or "gh").split(" ")


def repo_of(root):
    url = run(["git", "config", "--get", "remote.origin.url"], 30, root).stdout.strip()
    got = re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?$", url)
    if not got:
        raise Down("origin is not a GitHub repository")
    return got[1]


def seconds(m, key):
    return int(m["set"].get(key) or {"gh_timeout": 120, "scan_timeout": 300}[key])


def read_prs(root, m):
    """[(slug, branch, files)] for the open goals, plus the NOTE strings."""
    repo = repo_of(root)
    env = dict(os.environ, GH_REPO=repo)
    done = run(tool() + ["pr", "list", "--state", "open", "--limit", str(LIMIT), "--json", FIELDS], seconds(m, "gh_timeout"), root, env)
    try:
        prs = json.loads(done.stdout)
    except ValueError:
        prs = None
    if done.returncode or not isinstance(prs, list) or len(prs) >= LIMIT:
        raise Down("gh pr list did not give a usable answer")
    goals, notes, none = {}, [], 0
    for pr in prs:
        if not isinstance(pr, dict) or pr.get("isCrossRepository"):
            continue
        if "/%s/pull/" % repo not in str(pr.get("url", "")):
            raise Down("a pull request names another repository")
        branch, files = str(pr.get("headRefName", "")), [f.get("path", "") for f in pr.get("files") or [] if isinstance(f, dict)]
        slug = branch[5:] if re.match(r"loop/[a-z0-9-]+$", branch) else next((g[1] for g in map(GOAL.match, files) if g), "")
        if not slug:
            none += 1
            continue
        old = goals.setdefault(slug, [branch, set(), False])
        old[1] |= set(files)
        old[2] = old[2] or len(files) >= 100
    if none:
        notes.append("%d open pull requests have no goal file" % none)
    return goals, notes


def under(path, base):
    return path == base or path.startswith(base.rstrip("/") + "/")


def paths_of(root, m, page):
    inc, exc = [], []
    for p in sysmap.code_paths(root, m, page) + ["%s/%s.md" % (sysmap.folder(root), page)]:
        (exc if p.startswith(":(exclude)") else inc).append(p[len(":(exclude)"):] if p.startswith(":(exclude)") else p)
    return inc, exc


def hit(root, m, page, files):
    inc, exc = paths_of(root, m, page)
    return any(any(under(f, i) for i in inc) and not any(under(f, e) for e in exc) for f in files)


def task_of(root, slug, branch, repo, m):
    """The task: a task file's Goals line, else the goal file's title at the PR head, else 'no task'."""
    d = os.path.join(root, ".loop", "tasks")
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        text = sysmap.read(os.path.join(d, name)) or ""
        if re.search(r"^- Goals:.*(?<![a-z0-9-])%s(?![a-z0-9-])" % re.escape(slug), text, re.M):
            return clean((re.match(r"#\s*(.+)", text) or [0, name])[1])
    try:
        done = run(tool() + ["api", "-H", "Accept: application/vnd.github.raw", "repos/%s/contents/.loop/goals/%s.md?ref=%s" % (repo, slug, urllib.parse.quote(branch, safe="/"))],
                   seconds(sysmap.parse(root), "gh_timeout"), root, dict(os.environ, GH_REPO=repo))
        got = re.search(r"\(v1\.1\.0 Task (\d+)", (done.stdout or "").split("\n")[0], re.I) if not done.returncode else None
    except Down:
        got = None
    return "Task " + got[1] if got else "no task"


def marks(root, m):
    """({page: [mark text]}, [notes]) from the open goals; Down when the read fails."""
    goals, notes = read_prs(root, m)
    repo, out = repo_of(root), {}
    for slug in sorted(goals):
        branch, files, many = goals[slug]
        if many:
            notes.append("%s touches 100 files or more, not mapped" % clean(slug))
            continue
        for page in sorted({b[1] for b in m["boxes"]}):
            if hit(root, m, page, files):
                out.setdefault(page, []).append("%s: %s" % (clean(slug), task_of(root, slug, branch, repo, m)))
    return out, notes


def main_root(tree):
    got = run(["git", "worktree", "list", "--porcelain"], 30, tree).stdout.split("\n\n")[0].split("\n")
    path = next((l[9:] for l in got if l.startswith("worktree ")), "")
    if not path or "bare" in got or not os.path.isdir(path):
        raise Down("the main checkout cannot be found")
    return path


def scan(root, texts, m):
    """True when clean. Raises Down for any scan that did not finish; a hit returns False."""
    top = main_root(root)
    rel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-release", "scripts")
    done = run([sys.executable, "-c", sections.SCAN, rel, top], seconds(m, "scan_timeout"), top, None, json.dumps(texts))
    try:
        found = json.loads(done.stdout)
    except ValueError:
        raise Down("the private scan gave no answer")
    if done.returncode == 0 and found is None:
        return True
    if done.returncode == 1 and isinstance(found, list) and found[-1:] == ["PRIVATE_NAME"]:
        return False
    raise Down("the private scan could not run")


STAMP = re.compile(r"Marks read [0-9: -]+|Marks unavailable since [0-9-]+")


def stable(text):
    return STAMP.sub(lambda g: "Marks read T" if g[0].startswith("Marks read") else "Marks unavailable since D", text)


def keep(new, old):
    """The text to publish: the old text when only the time value differs; the first failure date is kept."""
    old = old or ""
    first = re.search(r"Marks unavailable since ([0-9]{4}-[0-9]{2}-[0-9]{2})", old)
    if first and "Marks unavailable since" in new:
        new = re.sub(r"Marks unavailable since [0-9-]+", "Marks unavailable since " + first[1], new)
    return old if stable(new) == stable(old) else new


def marked(root):
    """{name: fn(old text) -> text} for Home and the pictures, for docs.py publish; {} when the repo has no map file."""
    m = sysmap.parse(root)
    if m is None:
        return {}
    home = sysmap.read(os.path.join(root, sysmap.folder(root), "Home.md")) or ""
    if not sysmap.BLOCK.search(home):
        sys.exit("REFUSED: Home has no generated system map block. Fix: python3 skills/workflow-docs/scripts/sysmap.py write, then commit it.")
    plain = {"Home": home}
    plain.update({f: sysmap.read(os.path.join(root, sysmap.folder(root), f)) or "" for _, f, _, _ in m["systems"]})
    try:
        if not scan(root, plain, m):
            sys.exit("REFUSED: private text in Home or a system picture. Fix: take it out of the map file or the pages, then publish.")
        got, notes = marks(root, m)
        texts = build(root, m, home, got, notes)
        if not scan(root, dict({"goal:" + k: " ".join(v) for k, v in got.items()}, **texts), m):
            raise Down("a mark holds a private name")
    except Down:
        texts = build(root, m, home, None, [])
    return {k: (lambda old, v=v: keep(v, old)) for k, v in texts.items()}


def build(root, m, home, got, notes):
    day = now()
    stamp = "Marks read %s. %s" % (day, "; ".join(notes) + "." if notes else "") if got is not None else "Marks unavailable since %s." % day[:10]
    texts = {"Home": sysmap.home_text(root, m, home, got or {}, stamp.strip())}
    for s, f, t, _ in m["systems"]:
        texts[f] = sysmap.draw(root, m, s, t, got or {}, stamp.strip())
    return texts


if __name__ == "__main__":
    root = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.getcwd()
    if len(sys.argv) < 2 or sys.argv[1] != "marks":
        print(__doc__)
        sys.exit(0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2)
    try:
        print(" ".join(sorted(marks(root, sysmap.parse(root))[0])) if sysmap.parse(root) else "no map file")
    except Down as error:
        print("Marks unavailable: %s" % clean(error))
