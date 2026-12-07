#!/usr/bin/env python3
"""Review reads (v110-gate-hygiene, done lines 1 and 2): a plan or review reply ends with `READ: <40-hex head> full` (one line per read;
`READ: <40-hex> full for <short sha>` records an earlier commit's review; `partial` instead of `full` is recorded and refused later). The reply's CHECK rows
and READ lines are kept in the goal's state (checks, reads, reads_for). A merge whose CHECK row names a review is refused unless that review has a
recorded read whose head still matches: the branch's own files, bookkeeping aside, are the same at the read head and at the head being merged.
"full" is the reviewer's own word: this proves a read was recorded at the head, not that it was thorough. The module starts no process: callers pass
`run(argv) -> (returncode, stdout)`. Standard library only."""
import re

READ = re.compile(r"^\W*READ:\s*([0-9a-f]{40})\s+(full|partial)(?:\s+for\s+([0-9a-f]{7,40}))?\s*$", re.M | re.I)
CHECK = re.compile(r"^\W*CHECK:\s*([\w-]+)\s+(\S+)\s+(\d+)\s*$", re.M)
REGEN = (r"Regenerate START\.md for [\w.-]+", {"CLAUDE.md", "AGENTS.md", ".loop/START.md"})
PRREC = r"pr: record issue states and the lane's results"  # the tool's own commits at pr: bump, regen, the pr record
KIND = {"plan": "plan-review", "review": "review"}


def parse(text):
    """([(head, full?, for-short)], ["kind form passes", ...]) of one reply."""
    return [(h.lower(), w.lower() == "full", (s or "").lower()) for h, w, s in READ.findall(text)], [" ".join(m) for m in CHECK.findall(text)]


def bad_read(run, text, step, new):
    """"" or why READ_LINE refuses a reply: a READ line that is not shaped, not a commit on this branch, or missing where a new goal's review needs one."""
    if not new:
        return ""  # a goal started before this check: main's behaviour
    got, rows = parse(text)
    named = [r for r in rows if r.split()[0] == KIND.get(step)]
    if not named:
        return ""  # a reply that names no review for this step is none of this gate's business (main accepts any such line)
    for line in re.findall(r"^\W*READ:.*$", text, re.M):
        if not READ.match(line):
            return "a READ line is not `READ: <40-hex head> full` (a full sha from `git rev-parse HEAD`)"
    for head, _, _ in got:
        if run(["git", "merge-base", "--is-ancestor", head, "HEAD"])[0]:
            return "the READ sha %s is not a commit that HEAD contains (use `git rev-parse HEAD`, 40 hex)" % head[:12]
    return "" if any(not s for _, _, s in got) or not new else "the %s reply has no `READ: <40-hex head> full` line" % step


COUNT = re.compile(r"^\W*READ-COUNT:\s*(\d+)\s+of\s+(\d+)\s*$", re.M | re.I)
DIFF = ["git", "diff", "--no-ext-diff", "--no-color", "--no-renames", "--no-textconv", "-U3", "--submodule=short"]  # one pinned command: the reader copies it, the tool runs it


def diff_lines(run_bytes, base, head):
    """The line count of the pinned `git diff <merge-base of base and head>..<head>`, read as bytes (CR kept, newline-only split; a diff with no final newline counts its last line), or None when the base or head does not resolve."""
    code, mb = run_bytes(["git", "merge-base", base, head])
    if code or not mb.strip():
        return None
    code, data = run_bytes(DIFF + ["%s..%s" % (mb.decode("utf-8", "replace").strip(), head)])
    return None if code else data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)


def count_gap(run_bytes, text, base, head_now):
    """"" or why READ_COUNT_MISMATCH refuses a reply: every `READ: <head> full` line (full for an earlier commit too) needs a `READ-COUNT: <n> of <m>` line directly after it
    (or, when the reply has one READ line, anywhere in it); n must equal m, m must equal the line count of the pinned diff at that head, and a mark with no `for <short>` must name the branch HEAD.
    The numbers are the reader's own; this proves they match the tool's count, not that the diff was read."""
    lines = text.splitlines()
    reads_at = [i for i, line in enumerate(lines) if READ.match(line) and READ.match(line).group(2).lower() == "full"]
    for i in reads_at:
        head, short = READ.match(lines[i]).group(1).lower(), READ.match(lines[i]).group(3)
        near = COUNT.match(lines[i + 1]) if i + 1 < len(lines) else None
        found = near or (COUNT.search(text) if len(reads_at) == 1 else None)
        if not found:
            return "the READ line for %s has no `READ-COUNT: <n> of <m>` line after it; m is the line count of `%s <merge-base>..<head>`" % (head[:7], " ".join(DIFF))
        n, m = int(found.group(1)), int(found.group(2))
        if n != m:
            return "READ-COUNT %d of %d: the lines read and the lines the diff has differ" % (n, m)
        real = diff_lines(run_bytes, base, head)
        if real is None:
            return "READ-COUNT can't be checked: %s or %s does not resolve here" % (base, head[:7])
        if m != real:
            return "READ-COUNT says the diff has %d lines; `%s <merge-base>..%s` has %d lines" % (m," ".join(DIFF), head[:7], real)
        if not short and head != head_now:
            return "the READ line names %s, not the branch HEAD %s; read the diff at HEAD, or write the line `READ: <head> full for <short>`" % (head[:7], head_now[:7])
    return ""


def record(state, step, text, at):
    """Keep the reply's CHECK rows and READ lines in the goal's state; a re-run appends."""
    if not state.get("reads_from"):
        return  # nothing is recorded for a goal started before this check
    got, rows = parse(text)
    rows = [r for r in rows if r.split()[0] in KIND.values()]  # only the review checks: other CHECK rows (red-team, build-gate) are not this gate's
    have = state.setdefault("read_checks", {}).setdefault(step, []) if rows else []
    have.extend(r for r in rows if r not in have)  # a later reply never drops a recorded check; a step with no CHECK rows leaves no key
    for head, full, short in got:
        bucket = state.setdefault("reads_for" if short else "reads", {}).setdefault(step, [])
        bucket.append(dict({"head": head, "full": full, "step": step, "at": at}, **({"for": short} if short else {})))


def tool_map(cfg):
    """(the tool's own commits by file, the wiki prefix), keyed to the config's version_file and wiki_dir (VERSION, docs/wiki)."""
    vf, wiki = (cfg or {}).get("version_file") or "VERSION", ((cfg or {}).get("wiki_dir") or "docs/wiki").rstrip("/") + "/"
    return {vf: (r"Bump version to [\d.]+", {vf}), "CLAUDE.md": REGEN, "AGENTS.md": REGEN, ".loop/START.md": REGEN,
            ".loop/regression-issues.tsv": (PRREC, lambda f: f in {".loop/regression-issues.tsv", ".loop/regression-runs.tsv"} or f.startswith(wiki))}, wiki


def own(run, base, head, read, cfg=None):
    """The paths the branch's own commits changed since `read`, bookkeeping set aside: merge commits and the commits main brought in are not the branch's."""
    code, out = run(["git", "-c", "core.quotepath=false", "log", "--no-merges", "--no-renames", "--name-only", "--format=", "%s..%s" % (read, head), "^" + base])
    if code:
        return {"(git could not list the branch's own changes)"}  # fail closed: a base that does not resolve stales the read
    names = {p for p in out.splitlines() if p}
    tool, wiki = tool_map(cfg)
    return {p for p in names if not p.startswith((".loop/kept/", wiki, ".loop/regression-runs.tsv")) and not (p.startswith(".loop/goals/") and p.endswith(".plan.md"))
            and not (p in tool and tool_only(run, base, read, head, p, tool))}


def tool_only(run, base, read, head, path, tool):
    """True when every branch commit that changed this file since the read is the tool's own bump or regen commit: its exact message and a diff limited to the tool's files (the message and the file set are checked, not the content)."""
    rule, allowed = tool[path]
    commits = [x.split(" ", 1) for x in run(["git", "log", "--no-merges", "--format=%H %s", "%s..%s" % (read, head), "^" + base, "--", path])[1].splitlines() if x.strip()]
    for sha, subject in commits:
        files = {f for f in run(["git", "show", "--no-renames", "--name-only", "--format=", sha])[1].splitlines() if f}
        if not re.fullmatch(rule, subject) or not all((f in allowed) if isinstance(allowed, set) else allowed(f) for f in files):
            return False
    return bool(commits)


def done_lines(shown):
    """The goal file's "## Done lines" section from `git show` output, or None when the file was not there."""
    code, text = shown
    return None if code else text.split("## Done lines", 1)[-1].split("\n## ", 1)[0]


def touches_only(run, slug, read, head, path):
    """True when every commit that changed this goal file since the read is the tool's own touches commit ("Goal: <slug> touches") and
    changes only the Touches line; any other change to a goal file stales a read."""
    code, out = run(["git", "log", "--format=%H %s", "%s..%s" % (read, head), "--", path])
    commits = [x.split(" ", 1) for x in out.splitlines() if x.strip()]
    for sha, subject in commits:
        lines = run(["git", "show", "--format=", "-U0", sha, "--", path])[1].splitlines()
        edits = [x for x in lines if x[:1] in "+-" and not x.startswith(("+++", "---"))]
        if subject != "Goal: %s touches" % slug or not all(re.match(r"[+-]- Touches:", x) for x in edits):
            return False
    return bool(commits)


def review_gap(run, state, base, head, cfg=None):
    """None, or the refusal text, for a goal whose recorded CHECK rows name a review (plan-review, review) with no current recorded read."""
    if not state.get("reads_from"):
        return None  # a goal started before this check sees exactly main's behaviour
    sha = run(["git", "rev-parse", head])[1].strip()[:7]
    for step, kind in KIND.items():
        if not any(r.split()[0] == kind for r in (state.get("read_checks") or {}).get(step, [])):
            continue
        got = (state.get("reads") or {}).get(step) or []
        if not got:
            if state.get("reads_from"):
                return "the %s named in the CHECK line has no recorded read at this head (%s). Fix: run the review again, end its reply with `READ: <40-hex head> full`, then record it (REVIEW_UNREAD)" % (kind, sha)
            continue  # a goal started before this check: nothing recorded, nothing to refuse
        last = got[-1]
        if not last.get("full"):
            return "the %s read %s (not full). Fix: run it again over the full diff (REVIEW_NOT_FULL)" % (kind, last["head"][:7])
        code = run(["git", "merge-base", "--is-ancestor", last["head"], head])[0]
        differ = sorted(own(run, base, head, last["head"], cfg)) if not code else ["(the read head %s is not an ancestor of the head)" % last["head"][:7]]
        if step == "plan" and not code:  # a plan read goes stale only when the plan file itself changed since it
            plan = ".loop/goals/%s.plan.md" % state.get("slug")
            differ = [plan] if run(["git", "cat-file", "-e", "%s:%s" % (last["head"], plan)])[0] == 0 and run(["git", "diff", "--quiet", last["head"], head, "--", plan])[0] else []
            goal = ".loop/goals/%s.md" % state.get("slug")
            then, now = (done_lines(run(["git", "show", "%s:%s" % (ref, goal)])) for ref in (last["head"], head))
            differ += [goal] * (then is not None and then != now)  # the goal file's done lines changed since the plan was read
        differ = [p for p in differ if not (p == ".loop/goals/%s.md" % state.get("slug") and touches_only(run, state.get("slug"), last["head"], head, p))]
        if differ:
            more = " and %d more" % (len(differ) - 3) if len(differ) > 3 else ""
            return "the %s read %s; the branch's own files differ at %s: %s%s. Fix: run the review again at the head (REVIEW_STALE)" % (
                kind, last["head"][:7], sha, ", ".join(differ[:3]), more)
    return None
