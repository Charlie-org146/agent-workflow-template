#!/usr/bin/env python3
"""Ask whether a finished goal is released: cut a draft GitHub release or leave it.

usage: release.py ask|leave|show SLUG   |   release.py cut SLUG [--bump patch|minor|major] [--user]

ask shows the docs and verify steps and asks cut or leave; cut bumps the version, writes the changelog,
pushes and creates a DRAFT; it never publishes or merges.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")
if not sys.stdin or not sys.stdin.isatty():
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)

VERSION = re.compile(r"^\d+(\.\d+){2,3}$")
ASK = "Cut a release or leave it unreleased?"
DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-docs", "scripts", "docs.py")


def run(args, cwd=None, env=None):
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)


def origin_has_tag(tag, cwd=None):
    """True when origin holds the tag; False when it does not (ls-remote exit 2) or the repo has no origin at all. An origin
    that cannot be read (any other exit, 128 offline or bad remote) refuses: it is never read as 'no tag' (v110-spec-in-2, D1)."""
    if run(["git", "remote", "get-url", "origin"], cwd=cwd).returncode != 0:
        return False
    code = run(["git", "ls-remote", "--exit-code", "--tags", "origin", tag], cwd=cwd).returncode
    if code in (0, 2):
        return code == 0
    sys.exit("REFUSED: could not read origin's tags (git ls-remote exit %s), so tag %s cannot be shown free. Fix: reach origin, then run this again." % (code, tag))


def base_version(version, cwd=None):
    """The newest of VERSION and all v* tags, local and origin (#5883)."""
    out = run(["git", "tag", "--list", "v*"], cwd=cwd).stdout
    if run(["git", "remote", "get-url", "origin"], cwd=cwd).returncode == 0:
        r = run(["git", "ls-remote", "--tags", "origin", "v*"], cwd=cwd)
        r.returncode and sys.exit("REFUSED: could not read origin's tags. Fix: reach origin, then run again.")
        out += r.stdout.replace("refs/tags/", " ")
    found = [w[1:] for w in out.split() if VERSION.match(w[1:]) and w[0] == "v"] + [version] * bool(VERSION.match(version))
    return max(found, key=lambda v: [int(i) for i in v.split(".")] + [0] * (4 - v.count(".") - 1), default=version)


def git(*args, cwd=None, check=True):
    done = run(["git"] + list(args), cwd=cwd)
    if check and done.returncode:
        sys.exit("REFUSED: git %s: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout.strip()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def state_path(slug):
    if not re.match(r"^[a-z0-9][a-z0-9-]{0,50}$", slug):
        sys.exit("REFUSED: bad slug. Fix: lowercase letters, digits and dashes.")
    runs = os.path.join(os.path.abspath(git("rev-parse", "--git-common-dir")), "loop", "runs")
    os.makedirs(runs, exist_ok=True)
    return os.path.join(runs, slug + ".json")


def load(slug):
    try:
        return json.load(open(state_path(slug)))
    except OSError:
        sys.exit("REFUSED: no goal named %s. Fix: run it with workflow-delivery first." % slug)
    except ValueError:
        sys.exit("REFUSED: the run record for %s is not readable JSON." % slug)


def save(state, note=None):
    state["updated"] = now()
    if note:
        state.setdefault("log", []).append("%s %s" % (state["updated"], note))
    path = state_path(state["slug"])
    if state.get("one_review") or os.path.exists(path[:-5] + ".decisions.jsonl"):
        import importlib.util
        mon = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-monitoring", "scripts")
        sys.path.append(mon)  # graph's proctree
        spec = importlib.util.spec_from_file_location("pods_graph", os.path.join(mon, "graph.py"))
        graph = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(graph)
        graph.keep_stop(path, state)
    temp = path + ".%d.tmp" % os.getpid()
    with open(temp, "w") as handle:
        json.dump(state, handle, indent=2)
    os.replace(temp, path)


def finished(state):
    if state.get("release") in ("cut", "leave"):
        print("ALREADY %s %s" % (state["release"], state["slug"]))
        sys.exit(0)
    if state.get("status") not in ("done", "waiting") or not state.get("pr"):
        sys.exit("REFUSED: %s is %s with no finished pull request. Fix: finish it with workflow-delivery."
                 % (state["slug"], state.get("status")))


def toplevel(state):
    tree = state.get("worktree") or ""
    return git("rev-parse", "--show-toplevel", cwd=tree if os.path.isdir(tree) else None)


def do_leave(state, by):
    state.update(release="leave", status="done", step="release", waiting=None)
    save(state, "release leave, answered by " + by)
    print("LEFT %s unreleased (answered by %s). Nothing versioned changed." % (state["slug"], by))
    return 0


def cmd_ask(args):
    state = load(args.slug)
    if state.get("release") not in ("cut", "leave") and state.get("status") != "done":
        sys.exit("REFUSED: %s is %s, not done. Fix: finish it with workflow-delivery." % (args.slug, state.get("status")))
    finished(state)
    top = toplevel(state)
    if state.get("batch") and state.get("release") != "ask":
        need = auto_need(top, state) if auto_on(top) else None
        if need is None:
            return do_leave(state, "the batch")
        print("NEED %s: %s" % need)
        if need[0] == "leave":
            return do_leave(state, "the batch (%s)" % need[1])
    words = ["cut " + args.slug, "leave " + args.slug]
    state.update(status="waiting", step="release", release="ask", waiting={"ask": ASK, "words": words})
    save(state, "waiting: " + ASK)
    print("WAITING %s: %s" % (args.slug, ASK))
    print("PR: %s" % state.get("pr"))
    cfg = read_config(top)
    base = base_of(top, cfg)
    import release_docs
    print("\n".join(release_docs.docs_lines(top, cfg, base)))
    for line in docs_trouble(top, base, whole=True):
        print("DOCS, which cut will refuse: " + line)
    print("How to verify:\n%s" % (release_docs.verify_steps(top, args.slug) or "NONE YET, which cut will refuse."))
    print("Type exactly one of:\n  " + "\n  ".join(words))
    return 0


def auto_on(top):
    try:
        return read_config(top).get("release_auto") is True
    except (SystemExit, AttributeError):
        return False


def auto_need(top, state):
    base = base_of(top, read_config(top))
    rows = [line.split("\t") for line in git("diff", "--name-status", "--no-renames", base + "...HEAD", cwd=top, check=False).splitlines()]
    rows = [(r[0][0], r[-1]) for r in rows if len(r) > 1 and not r[-1].startswith(".loop/")]
    docs = re.compile(r"^(docs|tests?|dev/toy)/|\.md$|(^|/)test[-_.]|[-_.]test\.")
    code = [r for r in rows if not docs.search(r[1])]
    msgs = git("log", "--format=%s%n%b", base + "..HEAD", cwd=top, check=False)
    import autorelease
    fit, stop = autorelease.sibling("fit")
    if stop:
        sys.exit("REFUSED: %s. Fix: %s (%s)" % stop)
    part = fit.view(state, os.path.dirname(state_path(state["slug"]))).get("bump")
    part = part if part in ("minor", "major") else None
    if not code and not part:
        need = ("leave", "only docs, tests or .loop changed")
    else:
        why = ["the goal's bump, set with goal.py set" if part else "a code change: patch by default"]
        gone = [p for k, p in code if k == "D"]
        why += ["removes %s" % ", ".join(gone[:3])] * bool(gone)
        why += ["a commit says breaking"] * bool(re.search(r"BREAKING|^\w+(\([^)]*\))?!:", msgs, re.M))
        need = (part or "patch", "; ".join(why))
    state["release_need"], state["release_reason"] = need
    save(state, "release need %s: %s" % need)
    return need


def cmd_leave(args):
    state = load(args.slug)
    if state.get("release") == "cut":
        sys.exit("REFUSED: %s was already cut as v%s." % (args.slug, state.get("release_version")))
    return do_leave(state, "the user")


def cmd_show(args):
    state = load(args.slug)
    print("release=%s" % (state.get("release") or ""))
    for key in ("release_version", "release_url"):
        if state.get(key):
            print("%s=%s" % (key, state[key]))
    return 0


def read_config(top):
    try:
        return json.load(open(os.path.join(top, ".loop", "config.json")))
    except (OSError, ValueError):
        sys.exit("REFUSED: no readable .loop/config.json. Fix: run workflow-setup and merge its branch.")


def bump(version, part):
    if part == "major":
        sys.exit("REFUSED (MAJOR_GATE): a goal never bumps a major; a major ships only through review.py promote (REL-1).")
    if not VERSION.match(version):
        sys.exit("REFUSED: the version %r is not X.Y.Z or W.X.Y.Z. Fix: set it by hand." % version)
    numbers = [int(item) for item in version.split(".")]
    at = {"major": 0, "minor": 1}.get(part, len(numbers) - 1)
    numbers[at] += 1
    numbers[at + 1:] = [0] * (len(numbers) - at - 1)
    return ".".join(str(item) for item in numbers)


def doc_rows(top):
    try:
        lines = [line.rstrip("\n").partition("\t") for line in open(os.path.join(top, ".loop", "docs.tsv")) if line.strip() and line[0] != "#"]
    except OSError:
        return {}
    return {page: [i.strip() for i in paths.split(",") if i.strip()] for page, _, paths in lines}


def docs_trouble(top, base, fix=False, whole=False):
    if not doc_rows(top):
        return []
    done = run([sys.executable, DOCS, "audit", "--base", "" if whole else base] + ([] if fix and not whole else ["--dry-run"]), top)
    if done.returncode and not done.stdout.strip():
        return ["the docs audit failed: " + (done.stderr.strip().splitlines() or ["no output"])[-1]]
    return [l for l in done.stdout.splitlines() if not l.startswith(("UNTESTED", "SKIP", "MILESTONE", "DOCS", "NOTE"))] * bool(done.returncode)


def untouched(top, base, lines, filer=None):
    """DOC-19 and DOC-4 findings on pages the goal leaves alone go to filer, not a refusal."""
    made = run(["git", "log", "--format=%H", "--grep=^Wiki: re-render and re-stamp ", base + "..HEAD"], top).stdout.split()[::-1]
    spans = [a + b for a, b in zip([base + "..."] + [c + ".." for c in made], [c + "^" for c in made] + ["HEAD"])]
    diffs = [run(["git", "-c", "core.quotepath=off", "diff", "--name-only", "-z", span], top) for span in spans]
    if any(d.returncode for d in diffs) or run(["git", "merge-base", "--is-ancestor", "HEAD", base], top).returncode == 0:
        return lines
    kept, moved, files = [], {}, [f for d in diffs for f in d.stdout.split("\0")]
    names = set(files) | {f.rsplit("/", 1)[-1] for f in files}
    for line in lines:
        page = (re.match(r"(?:LINKS|HOME|HOWTO) (\S+): DOC-(?:19|4) ", line) or [0, 0])[1]
        if page and not {page, page + ".md", re.sub("^How-to-use-", "", page) + ".md"} & names:
            moved.setdefault(page, []).append(line)
        else:
            kept.append(line)
    for page, texts in sorted(moved.items()):
        print("FINDING %s: not touched by this goal; %s" % (page, filer(top, page, texts) if filer else "left for health"))
    return kept


def fails(command, top):
    flag = os.path.join(tempfile.gettempdir(), "skip%d" % os.getpid())
    code = run(["sh", "-c", command], top, dict(os.environ, TOY_SKIP_FILE=flag)).returncode
    return code not in (0, 77) and not (os.path.exists(flag) and not os.remove(flag))


def criteria_trouble(top, cfg):
    import review  # review imports release
    return review.criteria(top, cfg, doc_rows, fails)


def wiki_link(top):
    match = re.search(r"github\.com[:/](.+?)(\.git)?$", git("remote", "get-url", "origin", cwd=top, check=False))
    return "https://github.com/%s/wiki" % match.group(1) if match else ""


def base_of(top, cfg):
    base = cfg.get("base", "main")
    return "origin/" + base if run(["git", "rev-parse", "--verify", "--quiet", "origin/" + base], cwd=top).returncode == 0 else base


def subjects(base, cwd):
    lines = []
    for line in git("log", "--reverse", "--format=%H %s", base + "..HEAD", cwd=cwd).splitlines():
        sha, _, subject = line.partition(" ")
        files = git("diff-tree", "--no-commit-id", "--name-only", "-r", "-m", sha, cwd=cwd).splitlines()
        if not (files and all(name.startswith(".loop/") for name in files)):
            lines.append(" ".join(subject.split()))
    return lines


def changelog_text(old, version, day, bullets, steps):
    title = "## [%s] - %s" % (version, day) if re.search(r"^## \[", old, re.M) else "## v%s - %s" % (version, day)
    entry = "%s\n\n%s\n\n### How to verify\n\n%s\n" % (title, "\n".join("- " + item for item in bullets) or "- No code changes", steps)
    if not old.strip():
        return "# Changelog\n\n" + entry
    first = re.search(r"^## ", old, re.M)
    return old[:first.start()] + entry + "\n" + old[first.start():] if first else old.rstrip("\n") + "\n\n" + entry


def restore(cwd, files, sha_before, message):
    if git("rev-parse", "HEAD", cwd=cwd) != sha_before:
        if git("log", "-1", "--format=%s", cwd=cwd) != message:
            return print("NOTE: HEAD is not the release commit, so nothing was reset. Check the branch by hand.")
        git("reset", "--hard", "HEAD~1", cwd=cwd)
        print("RESTORED: removed the release commit")
    for name in files:
        if run(["git", "ls-files", "--error-unmatch", name], cwd=cwd).returncode == 0:
            git("checkout", "--", name, cwd=cwd, check=False)
        elif os.path.exists(os.path.join(cwd, name)):
            os.remove(os.path.join(cwd, name))
    print("RESTORED: %s" % ", ".join(files))


def cmd_cut(args):
    slug = args.slug
    state = load(slug)
    if state.get("batch") and not (args.user or getattr(args, "auto", False)):
        sys.exit("REFUSED: %s is a batch goal. A batch may answer leave, never cut. Fix: cut only when the human's "
                 "own message says \"cut %s\", then pass --user." % (slug, slug))
    finished(state)
    branch = state.get("branch") or "loop/" + slug
    cwd = toplevel(state)
    current = git("branch", "--show-current", cwd=cwd)
    if current != branch:
        sys.exit("REFUSED: %s is on branch %r, not %s. Fix: switch to %s first." % (cwd, current, branch, branch))
    if git("status", "--porcelain", "--untracked-files=no", cwd=cwd):
        sys.exit("REFUSED: uncommitted changes in %s. Fix: commit or set them aside first." % cwd)
    cfg = read_config(cwd)
    base = base_of(cwd, cfg)
    import autorelease
    held = autorelease.release_hold(cwd, "HEAD")
    held and sys.exit(held)
    import release_docs
    steps = release_docs.verify_steps(cwd, slug)
    if not steps:
        sys.exit("REFUSED: %s has no complete steps under ## Verify by hand. Fix: give every numbered step an Expect: "
                 "line in .loop/goals/%s.md, and commit it." % (slug, slug))
    trouble = docs_trouble(cwd, base, whole=True)
    if trouble:
        sys.exit("REFUSED: the docs audit found trouble:\n%s\nFix: run docs.py audit (workflow-docs), commit, and run "
                 "the release again." % "\n".join(trouble))
    unmet, left = criteria_trouble(cwd, cfg)
    if unmet:
        sys.exit("REFUSED: criteria without a passing regression row: %s." % ", ".join(unmet))
    import autorelease
    gp, stop = autorelease.sibling("gaps")
    stop and sys.exit("REFUSED: %s" % stop[0])
    try:
        gp.cut_gate(cwd, os.path.dirname(state_path(slug)), "origin/" + base)
    except gp.Refused as why:
        sys.exit("REFUSED: %s" % why)
    held = release_docs.debt(cwd, slug, os.path.dirname(state_path(slug)))
    held and sys.exit("REFUSED: deliver-first lines stand between this release and its cut:\n%s" % held)
    import review  # review imports release
    print(review.left_text(left).strip() or "LEFT 0 rows: every row ran or had a PASS on this commit")
    version_file = cfg.get("version_file") or "VERSION"
    if os.path.isabs(version_file) or ".." in version_file.split("/"):
        sys.exit("REFUSED: version_file must be a path inside the repo.")
    vpath, cpath = os.path.join(cwd, version_file), os.path.join(cwd, "CHANGELOG.md")
    old_version = open(vpath).read().strip() if os.path.exists(vpath) else "none"
    version = bump(base_version(old_version, cwd), args.bump) if os.path.exists(vpath) else "0.1.0"
    tag = "v" + version
    if run(["git", "rev-parse", "--verify", "--quiet", "refs/tags/" + tag], cwd=cwd).returncode == 0 or origin_has_tag(tag, cwd):
        sys.exit("REFUSED: tag %s already exists. Fix: pick another --bump or set the version by hand." % tag)
    import wiki  # wiki imports release
    bullets = subjects(base, cwd) + wiki.fixes_lines(cwd)
    day = now()[:10]
    old = open(cpath).read() if os.path.exists(cpath) else ""
    files, message, before = [version_file, "CHANGELOG.md"], "Release " + tag, git("rev-parse", "HEAD", cwd=cwd)
    state["step"] = "release"
    save(state, "cutting %s from %s" % (tag, old_version))
    open(vpath, "w").write(version + "\n")
    open(cpath, "w").write(changelog_text(old, version, day, bullets, steps))
    if run(["git", "add", "--"] + files, cwd).returncode or run(["git", "commit", "-m", message, "--"] + files, cwd).returncode:
        restore(cwd, files, before, message)
        sys.exit("REFUSED: could not commit the release files.")
    text = "\n".join("- " + item for item in bullets) + "\n\n## How to verify\n\n%s\n\n## Documentation\n\n%s\n\nPull request: %s\n" % (
        steps, "\n\n".join(release_docs.docs_lines(cwd, cfg, base)), state.get("pr", "")) + review.left_text(left)
    import autorelease
    stop = autorelease.private_check(cwd, base, {"release notes": text}, bool(git("ls-remote", "origin", branch, cwd=cwd, check=False)))
    if stop:
        restore(cwd, files, before, message)
        sys.exit("REFUSED: %s. Fix: %s (%s)" % stop)
    pushed = run(["git", "push", "-u", "origin", branch], cwd)
    if pushed.returncode:
        restore(cwd, files, before, message)
        sys.exit("REFUSED: push failed, release undone: " + pushed.stderr.strip()[:300])
    made = autorelease.sh_text(["gh", "release", "create", tag, "--draft", "--title", tag, "--target", branch], text,
                               "--notes-file", cwd)
    if made.returncode:
        restore(cwd, files, before, message)
        lease = run(["git", "push", "--force-with-lease=%s:%s" % (branch, git("rev-parse", "origin/" + branch, cwd=cwd, check=False)),
                     "origin", "%s:%s" % (before, branch)], cwd)
        if lease.returncode:
            print("NOTE: origin/%s still has the release commit; push the branch again to match." % branch)
        save(state, "cut %s failed at gh, restored" % tag)
        sys.exit("REFUSED: gh release create failed: " + (made.stderr or made.stdout).strip()[:300])
    url = (made.stdout.strip().splitlines() or [""])[-1]
    state.update(release="cut", release_version=version, release_url=url, status="done", waiting=None)
    save(state, "release cut %s draft %s" % (tag, url))
    print("CUT %s %s -> %s on %s (%d changelog lines)" % (slug, old_version, version, branch, len(bullets)))
    print("DRAFT " + url)
    print("You publish it. The draft stays unpublished until you do. Nothing was merged.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func in (("ask", cmd_ask), ("leave", cmd_leave), ("show", cmd_show)):
        item = sub.add_parser(name)
        item.add_argument("slug")
        item.set_defaults(func=func)
    item = sub.add_parser("cut")
    item.add_argument("slug")
    item.add_argument("--bump", choices=("patch", "minor", "major"), default="patch")
    item.add_argument("--user", action="store_true", help="the human's own message said to cut")
    item.set_defaults(func=cmd_cut)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
