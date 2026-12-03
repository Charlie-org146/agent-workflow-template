#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-delivery/scripts/task_issue.py skills/workflow-delivery/scripts/task_lists.py skills/workflow-delivery/scripts/task_record.py skills/workflow-delivery/scripts/task_start.py skills/workflow-delivery/scripts/goal.py
"""v110-fit-task-approval-2: the task-issue tool (done lines 1, 2), the Brief route of task_record.covers (3) and the lists freeze check (4).
Table-driven: each table is one regression row. A fake `gh` first on PATH, throwaway repos and ledgers in a temp dir, no network, no
real file read. Line 1 tables: TABLE_ISSUE. Line 3: TABLE_ROUTE, TABLE_AST, TABLE_ENV. Line 4: TABLE_FREEZE. Guards: PAGE, SIZES.
usage: test-task-issue.py [issue|route|ast|env|freeze|guards]  (no argument runs every table)"""
import hashlib
import inspect
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
scripts = os.path.join(root, "skills", "workflow-delivery", "scripts")
sys.path.insert(0, scripts)
sys.path.insert(0, os.path.join(root, "skills", "workflow-monitoring", "scripts"))
sys.dont_write_bytecode = True
import task_issue as ti  # noqa: E402
import task_lists as tl  # noqa: E402
import task_record as tr  # noqa: E402
import task_start as ts  # noqa: E402

TMP = tempfile.mkdtemp()
HOME = os.path.join(TMP, "home")
os.makedirs(HOME)
os.environ.update(HOME=HOME, USERPROFILE=HOME, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
failed, SEEN = [], []
ONLY = sys.argv[1] if len(sys.argv) > 1 else ""
BRIEFS = """# Draft task issues
## Template, milestone v1.1.0

### 1. Only what was asked
- For: a quote
- In this task:
  - Stage 1: FIT-2, FIT-3.
  - Metrics it must move: FIT-1.
- Not in this task: rewriting my requirements (FEAT-4); any other repository.
- Spending limit (proposed): 12h

### 2. Delivered as written
- In this task: FIT-4
- Not in this task: nothing else.

## Other, milestone v1.9.0

### 5. X
- In this task: a
- Not in this task: b
"""
TRUE, FALSE = "BRIEF_STARTS = True\n", "BRIEF_STARTS = False\n"
GOAL_IN, GOAL_NOT = ["Stage 1: FIT-2, FIT-3.", "Metrics it must move: FIT-1."], ["rewriting my requirements (FEAT-4)", "any other repository."]


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    ok or failed.append(text)


def run(*cmd, cwd=None, env=None):
    return subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, env=env)


class Repo:
    """A throwaway repo: a briefs copy kept by sha, one task file, a ledger, a goal file with lists, origin/main holding `ref_text`."""
    n = 0

    def __init__(self, ref_text=TRUE, rows=None, briefs=BRIEFS, goal_in=None, goal_not=None, freeze=True):
        Repo.n += 1
        self.top = os.path.join(TMP, "r%d" % Repo.n)
        os.makedirs(os.path.join(self.top, ".loop", "tasks"))
        os.makedirs(os.path.join(self.top, ".loop", "goals"))
        run("git", "init", "-q", self.top)
        self.git("config", "user.email", "t@example.test")
        self.git("config", "user.name", "t")
        self.git("remote", "add", "origin", "https://github.com/o/n.git")
        self.briefs = briefs
        self.raw = briefs.encode()
        self.sha = hashlib.sha256(self.raw).hexdigest()
        self.file = os.path.join(TMP, "briefs%d.md" % Repo.n)
        open(self.file, "wb").write(self.raw)
        loop = os.path.join(self.top, ".git", "loop")
        os.makedirs(os.path.join(loop, "runs"))
        json.dump({"task_page_copies": {self.sha: self.file}}, open(os.path.join(loop, "config.local.json"), "w"))
        self.rows = rows if rows is not None else [["o1", "2026-12-02T00:00:00Z", "operation", '"typed"', "task-1,sha256:" + self.sha[:32]]]
        self.ledger()
        self.task("- Goals: demo\n- Brief: b | %s | o1 | 1\n" % self.sha)
        self.goal(goal_in or GOAL_IN, goal_not or GOAL_NOT, freeze)
        self.origin(ref_text)

    def git(self, *a):
        return run("git", "-C", self.top, *a).stdout.strip()

    def ledger(self):
        open(os.path.join(self.top, ".git", "loop", "owner-words.tsv"), "w").write("".join("\t".join(r) + "\n" for r in self.rows))

    def task(self, text, name="t1"):
        open(os.path.join(self.top, ".loop", "tasks", name + ".md"), "w").write("# t\n- Release: v1.1.0\n" + text)

    def goal(self, gin, gnot, freeze=True):
        text = "# demo\n\n## Done lines\n\n1. x\n\n## Verify by hand\n\n<!-- steps -->\n"
        text = tl.write_sections(text, gin, gnot)
        open(os.path.join(self.top, ".loop", "goals", "demo.md"), "w").write(text)
        if freeze:
            json.dump({"lists_sha": tl.sha_of(tl.sections_text(text)[0])}, open(os.path.join(self.top, ".git", "loop", "runs", "demo.json"), "w"))

    def origin(self, text, ref="refs/remotes/origin/main"):
        path = os.path.join(self.top, "skills", "workflow-delivery", "scripts")
        os.makedirs(path, exist_ok=True)
        data = text if isinstance(text, bytes) else text.encode()
        open(os.path.join(path, "task_record.py"), "wb").write(data)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")
        self.git("update-ref", ref, self.git("rev-parse", "HEAD"))

    def covers(self, **kw):
        return tr.covers(self.top, "demo", ["1. x"], **kw)[0]


def table(name, rows, test, group=None):
    if ONLY and ONLY != (group or name):
        return
    SEEN.append(name)
    for case in rows:
        try:
            ok, why = test(*case[1:])
        except Exception as error:  # a toy case that crashes is a failed case, named
            ok, why = False, "raised %r" % (error,)
        check(ok, "%s/%s%s" % (name, case[0], "" if ok else ": " + str(why)))


# ---- line 1: the issue tool -------------------------------------------------------------------------------------------------
NAMES = os.path.join(TMP, "names.txt")
open(NAMES, "w").write("# a MADE-UP name for this toy only\nzzplantedname\n")
BIN = os.path.join(TMP, "bin")
os.makedirs(BIN)
FAKE = os.path.join(BIN, "gh")
open(FAKE, "w").write("""#!/usr/bin/env python3
import json, os, sys
mode, log = os.environ.get("FAKE_MODE", ""), os.environ["FAKE_LOG"]
a = sys.argv[1:]
open(log, "a").write(json.dumps(a) + "\\n")
if a[0] == "api":
    sys.exit(1) if mode == "api-fail" else print(os.environ.get("FAKE_MILESTONES", "v1.1.0\\nv1.9.0"))
elif a[:2] == ["issue", "list"]:
    sys.exit(1) if mode == "list-fail" else print("not json" if mode == "list-bad" else json.dumps([{"title": "t%d" % i} for i in range(1000)]) if mode == "list-1000" else os.environ.get("FAKE_ISSUES", "[]"))
elif a[:2] == ["issue", "create"]:
    if mode == "create-fail": sys.exit(1)
    if mode == "hang": __import__("time").sleep(5)
    open(log + ".body", "w").write(open(a[a.index("--body-file") + 1]).read())
    print("done" if mode == "bad-url" else "https://github.com/o/n/issues/7")
""")
os.chmod(FAKE, os.stat(FAKE).st_mode | stat.S_IEXEC)


def issue(repo, task="1", title="Only what was asked", mode="", extra=(), path=None, record="o1", remote=None, issues=None, milestones=None, sha=None, names=False):
    log = os.path.join(TMP, "gh%d.log" % Repo.n)
    open(log, "w").close()
    env = dict(os.environ, FAKE_MODE=mode, FAKE_LOG=log, PATH=path if path is not None else BIN + os.pathsep + os.environ["PATH"])
    env.pop("LOOP_PRIVATE_NAMES", None)
    names or env.update(LOOP_PRIVATE_NAMES=NAMES)  # names=True: no list at all (the scan must not read clean)
    issues is not None and env.update(FAKE_ISSUES=issues)
    milestones is not None and env.update(FAKE_MILESTONES=milestones)
    remote and repo.git("remote", "set-url", "origin", remote)
    old = (dict(os.environ), os.getcwd(), sys.argv, tempfile.tempdir)
    os.environ.clear()
    os.environ.update(env)
    tmpdir = os.path.join(TMP, "tmpd%d" % Repo.n)
    os.makedirs(tmpdir, exist_ok=True)
    tempfile.tempdir = tmpdir
    os.chdir(repo.top)
    sys.argv = ["task_issue.py", "open", repo.file, "--task", task, "--title", title, "--owner-record", record] + list(extra)
    out = []
    ti.TIMEOUT = 1 if mode == "hang" else 60
    real = hashlib.sha256
    sha and setattr(hashlib, "sha256", lambda raw=b"": type("H", (), {"hexdigest": lambda s: sha})())
    try:
        import io
        saved, sys.stdout = sys.stdout, io.StringIO()
        try:
            code = ti.main()
        except SystemExit as stop:
            code = str(stop)
        out.append(sys.stdout.getvalue())
        sys.stdout = saved
    finally:
        hashlib.sha256 = real
        os.environ.clear()
        os.environ.update(old[0])
        os.chdir(old[1])
        sys.argv, tempfile.tempdir = old[2], old[3]
    calls = [json.loads(x) for x in open(log).read().splitlines()]
    created = os.path.exists(log + ".body")
    left = os.listdir(tmpdir)
    return code, out[0], calls, created, left


def raw_repo(briefs=None, **kw):
    return Repo(briefs=briefs if briefs is not None else BRIEFS, **kw)


def writer(w):
    return lambda: Repo(rows=[["o1", "t", w, '"x"', "task-1,sha256:%s"]])


def opens(repo, title="Only what was asked", **kw):
    return issue(repo, title=title, **kw)


def fix_row(repo, sha_part=None, ids=None, w=None, rid="o1", extra_rows=(), fields=None):
    row = [rid, "2026-12-02T00:00:00Z", w or "operation", '"typed"', ids if ids is not None else "task-1,sha256:" + (sha_part or repo.sha[:32])]
    repo.rows = [row[:fields] if fields else row] + list(extra_rows)
    repo.ledger()
    return repo


def bad_text(text):
    r = Repo(briefs=text)
    return r


TABLE_ISSUE = [
    ("opens-title-body-milestone-byte-for-byte", lambda: Repo(), {}, lambda c: c[0] == 0 and c[1].startswith("https://github.com/o/n/issues/7") and c[3]
     and [x for x in c[2] if x[:2] == ["issue", "create"]][0][-1] == "v1.1.0" and "--title" in c[2][-1] and c[2][-1][c[2][-1].index("--title") + 1] == "Only what was asked"),
    ("other-repo-section-refused", lambda: Repo(), dict(task="5", title="X"), lambda c: "Template" in str(c[0]) and not c[3]),
    ("title-number-mismatch", lambda: Repo(), dict(title="Delivered as written"), lambda c: "not titled" in str(c[0]) and not c[3]),
    ("title-control-character", lambda: Repo(), dict(title="a\tb"), lambda c: "control" in str(c[0])),
    ("task-leading-zero", lambda: Repo(), dict(task="01"), lambda c: "digits" in str(c[0])),
    ("superseded-sha-refused", lambda: Repo(), dict(sha="910836ef" + "0" * 56), lambda c: "910836ef" in str(c[0]) and not c[3]),
    ("bom-refused", lambda: Repo(briefs="﻿" + BRIEFS), {}, lambda c: "BOM" in str(c[0])),
    ("cr-refused", lambda: Repo(briefs=BRIEFS.replace("\n", "\r\n")), {}, lambda c: "CR" in str(c[0])),
    ("oversize-refused", lambda: Repo(briefs=BRIEFS + "x" * 200001), {}, lambda c: "over" in str(c[0])),
    ("fenced-heading-ignored", lambda: Repo(briefs=BRIEFS.replace("### 2.", "```\n### 1. Only what was asked\n```\n### 2.")), {}, lambda c: c[0] == 0),
    ("indented-heading-refused", lambda: Repo(briefs=BRIEFS + "  ### 3. y\n"), {}, lambda c: "indented" in str(c[0])),
    ("comment-in-brief-section-refused", lambda: Repo(briefs=BRIEFS.replace("- For: a quote", "- For: <!-- x -->")), {}, lambda c: "comment" in str(c[0])),
    ("console-record-id", lambda: fix_row(Repo(), rid="C99"), dict(record="C99"), lambda c: "console" in str(c[0]) and not c[3]),
    ("console-cites-c-number", lambda: fix_row(Repo(), ids="task-1,C12,sha256:%s" % hashlib.sha256(BRIEFS.encode()).hexdigest()[:32]), {}, lambda c: "console" in str(c[0])),
    ("from-top-row", lambda: fix_row(Repo(), w="operation-top"), {}, lambda c: "writer" in str(c[0]) and not c[3]),
    ("delegated-row", lambda: fix_row(Repo(), w="operation-top:delegated:TD1:DOC-2:r1"), {}, lambda c: "writer" in str(c[0])),
    ("empty-writer", lambda: fix_row(Repo(), w=" "), {}, lambda c: "writer" in str(c[0])),
    ("worker-name-writer", lambda: fix_row(Repo(), w="w-some-worker"), {}, lambda c: "writer" in str(c[0])),
    ("operation-mac-writer-passes", lambda: fix_row(Repo(), w="operation-mac"), {}, lambda c: c[0] == 0),
    ("six-field-row", lambda: fix_row(Repo(), fields=None), {}, lambda c: c[0] == 0),
    ("duplicate-record-id", lambda: (lambda r: (r.rows.append(list(r.rows[0])), r.ledger(), r)[-1])(Repo()), {}, lambda c: "exactly one" in str(c[0])),
    ("start-answer-row-excluded", lambda: fix_row(Repo()) and (lambda r: (r.rows.__setitem__(0, ["o1", "t", "operation", '"approve start demo 1"', "task-1,sha256:%s" % r.sha[:32]]), r.ledger(), r)[-1])(Repo()), {}, lambda c: "exactly one" in str(c[0])),
    ("row-without-sha", lambda: fix_row(Repo(), ids="task-1"), {}, lambda c: "sha256" in str(c[0])),
    ("row-sha-15-digits", lambda: fix_row(Repo(), sha_part=hashlib.sha256(BRIEFS.encode()).hexdigest()[:15]), {}, lambda c: "sha256" in str(c[0])),
    ("row-other-sha", lambda: fix_row(Repo(), sha_part="0" * 32), {}, lambda c: "sha256" in str(c[0])),
    ("row-without-task-token", lambda: fix_row(Repo(), ids="sha256:%s" % hashlib.sha256(BRIEFS.encode()).hexdigest()[:32]), {}, lambda c: "task-1" in str(c[0])),
    ("ledger-missing", lambda: (lambda r: (os.remove(os.path.join(r.top, ".git", "loop", "owner-words.tsv")), r)[-1])(Repo()), {}, lambda c: "ledger" in str(c[0])),
    ("gh-missing", lambda: Repo(), dict(path=os.path.join(TMP, "empty")), lambda c: "failed" in str(c[0]) and not c[3]),
    ("milestone-missing", lambda: Repo(), dict(milestones="v9"), lambda c: "milestone" in str(c[0]) and not c[3]),
    ("gh-api-fails", lambda: Repo(), dict(mode="api-fail"), lambda c: "exited" in str(c[0]) and not c[3]),
    ("list-not-json", lambda: Repo(), dict(mode="list-bad"), lambda c: "JSON" in str(c[0])),
    ("list-fails", lambda: Repo(), dict(mode="list-fail"), lambda c: "exited" in str(c[0])),
    ("exactly-1000-issues", lambda: Repo(), dict(mode="list-1000"), lambda c: "1000" in str(c[0]) and not c[3]),
    ("same-title-open-or-closed", lambda: Repo(), dict(issues=json.dumps([{"title": "Only what was asked"}])), lambda c: "already exists" in str(c[0]) and not c[3]),
    ("different-case-title-is-not-a-duplicate", lambda: Repo(), dict(issues=json.dumps([{"title": "only what was asked"}])), lambda c: c[0] == 0),
    ("create-fails-says-may-exist", lambda: Repo(), dict(mode="create-fail"), lambda c: "may already exist" in str(c[0]) and not c[4]),
    ("bad-url", lambda: Repo(), dict(mode="bad-url"), lambda c: "no issue URL" in str(c[0])),
    ("create-timeout", lambda: Repo(), dict(mode="hang"), lambda c: "failed" in str(c[0]) and not c[4]),
    ("non-github-remote", lambda: Repo(), dict(remote="https://example.com/o/n.git"), lambda c: "github.com" in str(c[0]) and not c[2]),
    ("remote-credential-never-printed", lambda: Repo(), dict(remote="https://user:secrettok@gitlab.example.com/o/n.git"), lambda c: "github.com" in str(c[0]) and "secrettok" not in str(c[0]) and not c[2]),
    ("empty-remote-refused", lambda: Repo(), dict(remote=" "), lambda c: c[0] != 0),
    ("ssh-remote-parsed", lambda: Repo(), dict(remote="git@github.com:o/n.git"), lambda c: c[0] == 0),
    ("repo-flag-mismatch", lambda: Repo(), dict(extra=["--repo", "x/y"]), lambda c: "--repo" in str(c[0]) and not c[3]),
    ("planted-made-up-name-in-the-body-refused-before-any-gh-call", lambda: Repo(briefs=BRIEFS.replace("- For: a quote", "- For: zzplantedname quote")), {}, lambda c: "private-name scan said hit" in str(c[0]) and not c[2] and not c[3]),
    ("planted-made-up-name-in-the-title-refused-before-any-gh-call", lambda: Repo(briefs=BRIEFS.replace("### 1. Only what was asked", "### 1. zzplantedname ask")), dict(title="zzplantedname ask"), lambda c: "private-name scan said hit" in str(c[0]) and not c[2]),
    ("no-names-list-is-never-clean", lambda: Repo(), dict(names=True), lambda c: "private-name scan said none" in str(c[0]) and not c[2]),
    ("temp-body-removed", lambda: Repo(), {}, lambda c: c[0] == 0 and c[4] == []),
]


def t_issue(make, kw, pred):
    repo = make()
    c = issue(repo, **kw)
    return pred(c), "%r" % (str(c[0])[:120],)


# ---- line 3: the Brief route ------------------------------------------------------------------------------------------------
def break_ref(r):
    r.origin(FALSE)


def write_cfg(r, text):
    for path in (os.path.join(r.top, ".loop", "config.json"), os.path.join(r.top, ".git", "loop", "config.local.json")):
        open(path, "w").write(text)


def swapped(r):
    open(os.path.join(r.top, ".loop", "goals", "demo.md"), "w").write("# demo\n\n## Done lines\n\n1. x\n\n## Not in this goal\n- b\n\n## In this goal\n- a\n\n## Verify by hand\n")
    return r


def other_task(r):
    r.task("- Goals: demo\n", "t2")


def second_brief(r):
    r.task("- Goals: demo\n- Brief: b | %s | o1 | 1\n- Brief: b | %s | o1 | 1\n" % (r.sha, r.sha))


def state_wrong(r):
    json.dump({"lists_sha": "0" * 64}, open(os.path.join(r.top, ".git", "loop", "runs", "demo.json"), "w"))


TABLE_ROUTE = [
    ("on-lists-within-covered", lambda: Repo(), "covered"),
    ("off-origin-main-false-typed", lambda: Repo(ref_text=FALSE), "none"),
    ("goals-own-config-json-and-local-json-true-still-typed", lambda: (lambda r: (r.origin(FALSE), write_cfg(r, '{"task_brief_starts": true}'), r)[-1])(Repo()), "none"),
    ("in-item-beyond-brief", lambda: Repo(goal_in=["Stage 1: FIT-2, FIT-3.", "also rewrite the auth layer"]), "none"),
    ("not-in-item-dropped", lambda: Repo(goal_not=["any other repository."]), "none"),
    ("item-nbsp-never-matches", lambda: Repo(goal_in=["Stage 1: FIT-2, FIT-3.", "Metrics it must move: FIT-1."]), "none"),
    ("near-duplicate-item-case", lambda: Repo(goal_in=["stage 1: FIT-2, FIT-3.", "Metrics it must move: FIT-1."]), "none"),
    ("goal-added-after-freeze-lists-beyond-brief-refused-at-start", lambda: (lambda r: (r.goal(["not in the brief"], GOAL_NOT, freeze=False), r)[-1])(Repo()), "none"),
    ("lists-edited-after-freeze", lambda: (lambda r: (state_wrong(r), r)[-1])(Repo()), "none"),
    ("no-lists_sha-in-state-old-goal", lambda: Repo(freeze=False), "none"),
    ("sections-added-by-hand-no-sha", lambda: Repo(freeze=False), "none"),
    ("goal-without-sections", lambda: (lambda r: (open(os.path.join(r.top, ".loop", "goals", "demo.md"), "w").write("# d\n\n## Done lines\n\n1. x\n"), r)[-1])(Repo()), "none"),
    ("prose-line-in-goal-list", lambda: (lambda r: (open(os.path.join(r.top, ".loop", "goals", "demo.md"), "a").write(""), (lambda p: open(p, "w").write(open(p).read().replace("\n\n## Not in this goal", "\nextra prose\n\n## Not in this goal")))(os.path.join(r.top, ".loop", "goals", "demo.md")), r)[-1])(Repo()), "none"),
    ("comment-in-goal-title", lambda: (lambda r: (lambda p: open(p, "w").write(open(p).read().replace("# demo", "# demo <!-- x -->", 1)))(os.path.join(r.top, ".loop", "goals", "demo.md")) or r)(Repo()), "none"),
    ("goal-file-with-the-lists-swapped-is-none-not-a-crash", lambda: swapped(Repo()), "none"),
    ("owner-row-missing", lambda: (lambda r: (setattr(r, "rows", []), r.ledger(), r)[-1])(Repo()), "none"),
    ("from-top-row-opens-no-start", lambda: fix_row(Repo(), w="operation-top"), "none"),
    ("row-names-another-task", lambda: fix_row(Repo(), ids="task-2,sha256:%s" % hashlib.sha256(BRIEFS.encode()).hexdigest()[:32]), "none"),
    ("brief-n-under-other-repo-heading", lambda: (lambda r: (r.task("- Goals: demo\n- Brief: b | %s | o1 | 5\n" % r.sha), r)[-1])(Repo()), "none"),
    ("brief-n-leading-zero", lambda: (lambda r: (r.task("- Goals: demo\n- Brief: b | %s | o1 | 01\n" % r.sha), r)[-1])(Repo()), "none"),
    ("brief-n-retargeted-to-task-2-needs-its-own-row", lambda: (lambda r: (r.task("- Goals: demo\n- Brief: b | %s | o1 | 2\n" % r.sha), r)[-1])(Repo()), "none"),
    ("two-brief-lines", lambda: (lambda r: (second_brief(r), r)[-1])(Repo()), "none"),
    ("two-task-files-list-the-goal", lambda: (lambda r: (other_task(r), r)[-1])(Repo()), "none"),
    ("goals-line-slug-prefix-not-covered", lambda: (lambda r: (r.task("- Goals: demo-other-1\n- Brief: b | %s | o1 | 1\n" % r.sha), r)[-1])(Repo()), "none"),
    ("page-line-is-final-brief-ignored", lambda: (lambda r: (r.task("- Goals: demo\n- Page: p | %s | o1\n- Brief: b | %s | o1 | 1\n" % ("0" * 64, r.sha)), r)[-1])(Repo()), "none"),
    ("copy-edited-after-registration", lambda: (lambda r: (open(r.file, "ab").write(b"x"), r)[-1])(Repo()), "none"),
    ("copy-is-a-symlink", lambda: (lambda r: (os.remove(r.file), os.symlink(__file__, r.file), r)[-1])(Repo()), "none"),
    ("no-copy-on-this-machine", lambda: (lambda r: (os.remove(os.path.join(r.top, ".git", "loop", "config.local.json")), r)[-1])(Repo()), "none"),
    ("mixed-inline-and-nested-in-items", lambda: Repo(briefs=BRIEFS.replace("- In this task:\n", "- In this task: FIT-9\n")), "none"),
    ("duplicate-section-in-copy", lambda: Repo(briefs=BRIEFS + "\n## Template, milestone v1.1.0\n\n### 1. Again\n"), "none"),
]


def t_route(make, want):
    repo = make()
    got = repo.covers()
    return got == want, got


# ---- brief_starts_on: the ast table, the environment, the ref ----------------------------------------------------------------
ONE = TRUE
TABLE_AST = [(n, t, w) for n, t, w in [
    ("true", TRUE, True), ("parenthesised-true-is-the-same-constant", "BRIEF_STARTS = (True)\n", True), ("false", FALSE, False),
    ("one", "BRIEF_STARTS = 1\n", False), ("not-false", "BRIEF_STARTS = not False\n", False),
    ("docstring-line", '"""\nBRIEF_STARTS = True\n"""\n' + FALSE, False), ("comment-line", "# BRIEF_STARTS = True\n" + FALSE, False),
    ("if-false-body", "if False:\n    BRIEF_STARTS = True\n", False), ("nested-in-def", "def f():\n    BRIEF_STARTS = True\n", False),
    ("nested-in-try", "try:\n    BRIEF_STARTS = True\nexcept Exception:\n    pass\n", False), ("two-true", TRUE + TRUE, False),
    ("later-false", TRUE + FALSE, False), ("annotated", "BRIEF_STARTS: bool = True\n", False), ("augmented", TRUE + "BRIEF_STARTS += 1\n", False),
    ("tuple-target", "BRIEF_STARTS, x = True, 1\n", False), ("walrus", "(BRIEF_STARTS := True)\n", False),
    ("import-as", TRUE + "import os as BRIEF_STARTS\n", False), ("from-import", TRUE + "from os import BRIEF_STARTS\n", False),
    ("for-target", TRUE + "for BRIEF_STARTS in []:\n    pass\n", False), ("with-as", TRUE + "with open(__file__) as BRIEF_STARTS:\n    pass\n", False),
    ("except-as", TRUE + "try:\n    pass\nexcept Exception as BRIEF_STARTS:\n    pass\n", False), ("class", TRUE + "class BRIEF_STARTS:\n    pass\n", False),
    ("async-def", TRUE + "async def BRIEF_STARTS():\n    pass\n", False), ("def", TRUE + "def BRIEF_STARTS():\n    pass\n", False),
    ("match-capture", TRUE + "match 1:\n    case BRIEF_STARTS:\n        pass\n", False), ("del", TRUE + "del BRIEF_STARTS\n", False),
    ("global", TRUE + "def g():\n    global BRIEF_STARTS\n", False), ("nonlocal", TRUE + "def g():\n    def h():\n        nonlocal BRIEF_STARTS\n", False),
    ("argument", TRUE + "def g(BRIEF_STARTS):\n    pass\n", False), ("non-utf8-blob", b"\xff\xfe" + b"BRIEF_STARTS = True\n", False),
    ("syntax-error", "BRIEF_STARTS = = True\n", False), ("empty", "", False)]]


def t_ast(text, want):
    return Repo(ref_text=text).__class__ and tr.brief_starts_on(Repo(ref_text=text).top) is want, text


def t_ast_one(text, want):
    got = tr.brief_starts_on(Repo(ref_text=text).top)
    return got is want, "%r -> %r" % (text[:40], got)


def env_case(var, value):
    repo = Repo(ref_text=TRUE)
    other = Repo(ref_text=FALSE)
    os.environ[var] = value(other) if callable(value) else value
    try:
        return tr.brief_starts_on(repo.top) is True, var
    finally:
        del os.environ[var]


def t_env(var, value):
    return env_case(var, value)


def ref_case(kind):
    repo = Repo(ref_text=FALSE)
    if kind == "local-branch-named-origin-main-holds-true":
        repo.origin(TRUE, ref="refs/heads/origin/main") or repo.git("update-ref", "refs/remotes/origin/main", repo.git("rev-parse", "HEAD~1"))
        return tr.brief_starts_on(repo.top) is False
    if kind == "replace-ref-for-the-true-blob":
        blob = repo.git("rev-parse", "refs/remotes/origin/main:skills/workflow-delivery/scripts/task_record.py")
        new = run("git", "-C", repo.top, "hash-object", "-w", "--stdin", cwd=None).stdout
        proc = subprocess.run(["git", "-C", repo.top, "hash-object", "-w", "--stdin"], input=TRUE, capture_output=True, text=True)
        repo.git("replace", blob, proc.stdout.strip())
        return tr.brief_starts_on(repo.top) is False
    if kind == "ref-missing":
        repo.git("update-ref", "-d", "refs/remotes/origin/main")
        return tr.brief_starts_on(repo.top) is False
    if kind == "ref-without-the-file":
        repo.git("rm", "-q", "-r", "skills")
        repo.git("commit", "-q", "-m", "gone")
        repo.git("update-ref", "refs/remotes/origin/main", repo.git("rev-parse", "HEAD"))
        return tr.brief_starts_on(repo.top) is False
    if kind == "working-copy-true-main-false":
        open(os.path.join(repo.top, "skills", "workflow-delivery", "scripts", "task_record.py"), "w").write(TRUE)
        return tr.brief_starts_on(repo.top) is False
    if kind == "working-copy-false-main-true":
        repo.origin(TRUE)
        open(os.path.join(repo.top, "skills", "workflow-delivery", "scripts", "task_record.py"), "w").write(FALSE)
        return tr.brief_starts_on(repo.top) is True
    if kind == "git-not-found":
        old, os.environ["PATH"] = os.environ["PATH"], os.path.join(TMP, "empty")
        try:
            return tr.brief_starts_on(repo.top) is False
        finally:
            os.environ["PATH"] = old
    if kind == "git-times-out":
        real = subprocess.run
        subprocess.run = lambda *a, **k: (_ for _ in ()).throw(subprocess.TimeoutExpired("git", 1))
        try:
            return tr.brief_starts_on(repo.top) is False
        finally:
            subprocess.run = real
    return False


TABLE_REF = [(k, k) for k in ("local-branch-named-origin-main-holds-true", "replace-ref-for-the-true-blob", "ref-missing", "ref-without-the-file",
                              "working-copy-true-main-false", "working-copy-false-main-true", "git-not-found", "git-times-out")]


def t_ref(kind):
    return ref_case(kind), kind


def other_dir(repo):
    return os.path.join(repo.top, ".git")


TABLE_ENV = [(v, v, lambda other: other_dir(other)) for v in ("GIT_DIR",)] + [
    ("GIT_NAMESPACE", "GIT_NAMESPACE", "elsewhere"), ("GIT_OBJECT_DIRECTORY", "GIT_OBJECT_DIRECTORY", lambda o: os.path.join(o.top, ".git", "objects")),
    ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_ALTERNATE_OBJECT_DIRECTORIES", lambda o: os.path.join(o.top, ".git", "objects")),
    ("GIT_REPLACE_REF_BASE", "GIT_REPLACE_REF_BASE", "refs/x/"), ("GIT_CONFIG_COUNT", "GIT_CONFIG_COUNT", "1")]


# ---- line 4: freeze check and the sections ----------------------------------------------------------------------------------
def fz(repo, gin, gnot):
    try:
        tl.freeze_check(repo.top, "demo", gin, gnot)
        return "ok"
    except (tl.Refused, tr.Refused) as why:
        return str(why)


TABLE_FREEZE = [
    ("within", lambda: Repo(), GOAL_IN, GOAL_NOT, lambda s: s == "ok"),
    ("in-item-beyond-names-item", lambda: Repo(), ["x beyond"], GOAL_NOT, lambda s: "x beyond is beyond" in s),
    ("not-in-item-dropped-prints-paste-text", lambda: Repo(), GOAL_IN, ["any other repository."], lambda s: "paste: - rewriting my requirements" in s),
    ("goal-on-no-task-file-freezes-as-before", lambda: (lambda r: (os.remove(os.path.join(r.top, ".loop", "tasks", "t1.md")), r)[-1])(Repo()), ["anything"], ["x"], lambda s: s == "ok"),
    ("task-file-without-brief-skipped", lambda: (lambda r: (r.task("- Goals: demo\n"), r)[-1])(Repo()), ["anything"], ["x"], lambda s: s == "ok"),
    ("missing-copy-refuses", lambda: (lambda r: (os.remove(os.path.join(r.top, ".git", "loop", "config.local.json")), r)[-1])(Repo()), GOAL_IN, GOAL_NOT, lambda s: "no copy" in s),
    ("copy-sha-mismatch-refuses", lambda: (lambda r: (open(r.file, "ab").write(b"x"), r)[-1])(Repo()), GOAL_IN, GOAL_NOT, lambda s: "does not match" in s),
    ("second-task-file-exceeds", lambda: (lambda r: (r.task("- Goals: demo\n- Brief: b | %s | o1 | 2\n" % r.sha, "t2"), r)[-1])(Repo()), GOAL_IN, GOAL_NOT, lambda s: "beyond" in s),
    ("page-and-brief-file-still-checked", lambda: (lambda r: (r.task("- Goals: demo\n- Page: p | %s | o1\n- Brief: b | %s | o1 | 1\n" % ("0" * 64, r.sha)), r)[-1])(Repo()), ["z"], GOAL_NOT, lambda s: "beyond" in s),
]


def t_freeze(make, gin, gnot, pred):
    s = fz(make(), gin, gnot)
    return pred(s), s


def t_sections():
    base = "# g\n\n## Done lines\n\n1. one\n2. two\n\n## Verify by hand\n\n<!-- steps -->\n"
    new = tl.write_sections(base, ["a\nb", "c"], ["d"])
    lines = ts.frozen_lines
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, ".loop", "goals"))
    open(os.path.join(d, ".loop", "goals", "g.md"), "w").write(new)
    checks = [("done-lines-read-back-unchanged", lines(d, "g") == ["1. one", "2. two"]), ("newline-in-item-collapsed", "- a b\n" in new),
              ("sections-before-verify-and-not-on-line-1", new.index("## In this goal") < new.index("## Verify by hand") and new.splitlines()[0] == "# g"),
              ("items-read-back", tl.goal_items(new) == (["a b", "c"], ["d"]))]
    try:
        tl.write_sections(base, ["# x"], ["d"])
        checks.append(("hash-item-refused", False))
    except tl.Refused:
        checks.append(("hash-item-refused", True))
    for name, ok in checks:
        check(ok, "freeze/%s" % name)


def t_guards():
    import auto
    check(tr.START_ANSWER.pattern == auto.START_ANSWER.pattern and tr.START_ANSWER.flags == auto.START_ANSWER.flags, "guards/START_ANSWER-equal-to-auto")
    pins = {"one_page": "2854e64cd464512a", "read": "112f269c769998d6", "sections": "5d2bd2e7717b1243", "page_items": "b6ac9ab20ce99a42", "approved_lines": "106e93b74983144c"}
    for name, sha in pins.items():
        check(hashlib.sha256(inspect.getsource(getattr(tr, name)).encode()).hexdigest()[:16] == sha, "guards/page-code-%s-byte-identical" % name)
    for name in ("task_record.py", "goal.py", "task_start.py", "task_lists.py", "task_issue.py"):
        size = len(open(os.path.join(scripts, name), "rb").read().replace(b"\r\n", b"\n"))
        check(size < 20480, "guards/%s under 20,480 bytes (%d)" % (name, size))
    repo = Repo()
    check(tr.covers(repo.top, "demo", ["1. x"]) == ("covered", "o1", []), "guards/covers-without-lists-reads-the-goals-own-and-covers-when-on")
    off = Repo(ref_text=FALSE)
    check(tr.covers(off.top, "demo", ["1. x"])[0] == "none", "guards/covers-without-lists-is-none-when-off")
    src = open(os.path.join(scripts, "task_record.py")).read()
    import ast
    names = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Name) and n.id == "BRIEF_STARTS"]
    check(len(re.findall(r"^BRIEF_STARTS = False(?:  #.*)?$", src, re.M)) == 1 and len(names) == 1 and isinstance(names[0].ctx, ast.Store), "guards/the-switch-is-one-False-line-and-nothing-reads-it")
    check("config.json" not in inspect.getsource(tr.brief_starts_on) and "config.json" not in inspect.getsource(tr.brief_covers) and "open(" not in inspect.getsource(tr.brief_starts_on), "guards/the-decision-reads-no-config")
    both = tl.beyond(["a"], ["b"], ["a"], ["b"])
    check(both == [], "guards/beyond-empty-when-equal")


# ---- goal.py new itself: the real command in a throwaway repo (the wiring, the refusal text, no branch left on a refusal) -----------
def e2e(ins, nots, task=True, copy=True, mutate=None, brief_lines=None, done="one", touches=None):
    d = tempfile.mkdtemp(dir=TMP)
    top = os.path.join(d, "r")
    run("git", "init", "-q", "-b", "main", top)
    for k, v in (("user.email", "t@example.test"), ("user.name", "t")):
        run("git", "-C", top, "config", k, v)
    os.makedirs(os.path.join(top, ".loop", "tasks"))
    open(os.path.join(top, ".loop", "config.json"), "w").write('{"base": "main"}')
    raw = BRIEFS.encode()
    sha = hashlib.sha256(raw).hexdigest()
    copy_path = os.path.join(d, "briefs.md")
    open(copy_path, "wb").write(raw)
    loop = os.path.join(top, ".git", "loop")
    os.makedirs(loop)
    copy and json.dump({"task_page_copies": {sha: copy_path}}, open(os.path.join(loop, "config.local.json"), "w"))
    brief = brief_lines if brief_lines is not None else "- Brief: b | %s | o1 | 1\n" % sha
    task and open(os.path.join(top, ".loop", "tasks", "t1.md"), "w").write("# t\n- Release: v1.1.0\n- Goals: demo\n" + brief)
    mutate and mutate(copy_path)
    run("git", "-C", top, "add", "-A")
    run("git", "-C", top, "commit", "-q", "-m", "i")
    flow = os.path.join(d, "flow.json")
    import proctree
    json.dump({"steps": {s: "x" for s in proctree.FLOW}}, open(flow, "w"))
    env = {"PATH": os.environ["PATH"], "HOME": d, "USERPROFILE": d, "LOOP_FLOW": flow, "LOOP_ROLE": "worker", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}  # nothing else of the caller's
    cmd = [sys.executable, os.path.join(scripts, "goal.py"), "new", "demo", "--here", "--goal", "g", "--done", done]
    touches and cmd.extend(["--touches", touches])
    for x in ins:
        cmd += ["--in", x]
    for x in nots:
        cmd += ["--not-in", x]
    got = subprocess.run(cmd, cwd=top, capture_output=True, text=True, env=env)
    branch = run("git", "-C", top, "branch", "--show-current").stdout.strip()
    return got, top, branch, os.path.exists(os.path.join(top, ".loop", "goals", "demo.md")) and branch != "main"


def refused_clean(c, word=""):
    got, top, branch, made = c
    return got.returncode != 0 and "REFUSED" in got.stdout + got.stderr and "Traceback" not in got.stderr and branch == "main" and not made and word in got.stdout + got.stderr


def frozen_ok(c):
    got, top, branch, made = c
    state = os.path.join(top, ".git", "loop", "runs", "demo.json")
    return got.returncode == 0 and "FROZEN demo" in got.stdout and branch == "loop/demo" and made and ts.frozen_lines(top, "demo") == ["1. one"]


def swap(path):
    open(path, "ab").write(b"x")


TABLE_GOALNEW = [
    ("lists-within-freeze-with-sections-and-lists_sha", lambda: e2e(GOAL_IN, GOAL_NOT), lambda c: frozen_ok(c) and json.load(open(os.path.join(c[1], ".git", "loop", "runs", "demo.json"))).get("lists_sha") and "## In this goal" in open(os.path.join(c[1], ".loop", "goals", "demo.md")).read()),
    ("in-item-beyond-the-brief-refused-no-branch", lambda: e2e(["not in the brief"], GOAL_NOT), lambda c: refused_clean(c, "not in the brief")),
    ("not-in-item-dropped-refused-with-paste-text", lambda: e2e(GOAL_IN, ["any other repository."]), lambda c: refused_clean(c, "paste: - rewriting")),
    ("missing-copy-refuses-clean-not-a-traceback", lambda: e2e(GOAL_IN, GOAL_NOT, copy=False), lambda c: refused_clean(c, "no copy")),
    ("copy-sha-mismatch-refuses-clean", lambda: e2e(GOAL_IN, GOAL_NOT, mutate=swap), lambda c: refused_clean(c, "does not match")),
    ("two-brief-lines-refuse-clean", lambda: e2e(GOAL_IN, GOAL_NOT, brief_lines="- Brief: b | x | o1 | 1\n- Brief: b | y | o1 | 1\n"), lambda c: refused_clean(c, "Brief lines")),
    ("only-in-given-refused", lambda: e2e(GOAL_IN, []), lambda c: refused_clean(c, "both")),
    ("item-in-both-lists-refused", lambda: e2e(["same"], ["same"]), lambda c: refused_clean(c, "both goal lists")),
    ("goal-on-no-task-file-freezes-as-before", lambda: e2e(["anything"], ["else"], task=False), frozen_ok),
    ("done-line-holding-the-verify-heading-refused-before-any-branch", lambda: e2e(GOAL_IN, GOAL_NOT, done="add a ## Verify by hand note"), lambda c: refused_clean(c, "Verify by hand")),
    ("touches-value-holding-the-verify-heading-refused-before-any-branch", lambda: e2e(GOAL_IN, GOAL_NOT, touches="a\n## Verify by hand\nb"), lambda c: refused_clean(c, "Verify by hand")),
    ("touches-value-holding-the-in-heading-refused-before-any-branch", lambda: e2e(GOAL_IN, GOAL_NOT, touches="a\n## In this goal\n- z"), lambda c: refused_clean(c)),
    ("no-lists-given-freezes-as-before", lambda: e2e([], []), frozen_ok),
]


def t_goalnew(make, pred):
    c = make()
    return bool(pred(c)), (c[0].stdout + c[0].stderr)[-160:]


def main():
    if not ONLY or ONLY == "issue":
        table("issue", [(c[0],) + c[1:] for c in TABLE_ISSUE], t_issue)
    if not ONLY or ONLY == "route":
        table("route", TABLE_ROUTE, t_route)
        table("route-covered-keeps-every-safety-item", [("unlisted-asks-all", lambda: Repo())], lambda make: (lambda r: (ts.unlisted(r.top, "demo", [{"class": "money", "files": []}]) == [{"class": "money", "files": [], "n": 1}], "unlisted kept the item"))(make()), group="route")
    if not ONLY or ONLY == "ast":
        table("ast", TABLE_AST, t_ast_one)
        table("ref", TABLE_REF, t_ref, group="ast")
    if not ONLY or ONLY == "env":
        table("env", TABLE_ENV, t_env)
    if not ONLY or ONLY == "freeze":
        table("freeze", TABLE_FREEZE, t_freeze)
        t_sections()
    if not ONLY or ONLY == "goalnew":
        table("goalnew", [(c[0],) + c[1:] for c in TABLE_GOALNEW], t_goalnew)
    if not ONLY or ONLY == "guards":
        t_guards()
    shutil.rmtree(TMP, ignore_errors=True)
    print("%d failed" % len(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
