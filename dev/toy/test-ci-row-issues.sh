#!/bin/bash
# windows: ok
# reads: skills/workflow-regression/scripts/lanes_cli.py skills/workflow-regression/scripts/actions.py skills/workflow-regression/scripts/runs.py
# Main's full run on GitHub files and closes one issue per failing row (v110-ci-row-issues). usage: test-ci-row-issues.sh
# Value: protects=a failing row on main's push, schedule or dispatch run opens or updates its issue and a passing row closes it, a pull
#   request or local run without --live files none, and issues: write sits on the regression job only; fails_when=the written
#   regression.yml makes a push run dry again, grants a PR run or another job a write, or files from a non-main ref;
#   why_new=a push run printed WOULD and filed nothing; seam=in-memory gh and the written workflow's own inline block; no_claim=GitHub itself
here=$(cd "$(dirname "$0")/../.." && pwd)
exec python3 -I - "$here" <<'PYTHON_TOY'
import contextlib, io, json, os, re, subprocess, sys, tempfile

root = sys.argv[1]
TAB, NL = chr(9), chr(10)
real_run, failed = subprocess.run, []
HEAD = "# id" + TAB + "level" + TAB + "command" + TAB + "goal" + TAB + "seen_red" + TAB + "description" + TAB + "category" + TAB + "link" + NL


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    ok or failed.append(text)


class Gh:
    """gh in memory: the open regression issues, and every call kept."""

    def __init__(self, issues):
        self.issues, self.calls = issues, []

    def creates(self):
        return [c for c in self.calls if c[:2] == ["issue", "create"]]

    def __call__(self, argv, **kw):
        if not argv or argv[0] != "gh":
            return real_run(argv, **kw)
        args = list(argv[1:])
        self.calls.append(args)
        out = ""
        if args[:1] == ["api"] and args[1].endswith("/comments"):
            out = NL.join(c["body"] for i in self.issues if "issues/%d/" % i["number"] in args[1] for c in i["comments"])
        elif args[:1] == ["api"]:
            out = NL.join(json.dumps({k: i[k] for k in ("number", "state", "body", "labels")}) for i in self.issues if i["state"] == "OPEN")
        elif args[:2] == ["issue", "create"]:
            with open(args[args.index("--body-file") + 1], encoding="utf-8") as f:
                body = f.read()
            self.issues.append({"number": max([i["number"] for i in self.issues] + [0]) + 1, "state": "OPEN", "body": body, "comments": [],
                                "labels": [{"name": "regression"}, {"name": "defect"}]})
        elif args[:2] in (["issue", "close"], ["issue", "reopen"]):
            for i in self.issues:
                if str(i["number"]) == args[2]:
                    i["state"] = "CLOSED" if args[1] == "close" else "OPEN"
        elif args[:2] == ["issue", "comment"]:
            for i in self.issues:
                if str(i["number"]) == args[2]:
                    with open(args[args.index("--body-file") + 1], encoding="utf-8") as f:
                        i["comments"].append({"body": f.read()})
        return subprocess.CompletedProcess(argv, 0, out, "")


def git(cwd, *a):
    real_run(["git"] + list(a), cwd=cwd, check=True, capture_output=True)


def write_yml(tmp):
    """The workflow exactly as regression.py workflow writes it into a toy repo."""
    git(tmp, "init", "-q", "-b", "main", ".")
    git(tmp, "config", "user.email", "t@example.test")
    git(tmp, "config", "user.name", "t")
    os.makedirs(os.path.join(tmp, ".loop"))
    json.dump({"base": "main"}, open(os.path.join(tmp, ".loop", "config.json"), "w"))
    open(os.path.join(tmp, ".loop", "regression.tsv"), "w").write(HEAD)
    git(tmp, "add", "-A")
    git(tmp, "commit", "-qm", "init")
    script = os.path.join(root, "skills", "workflow-regression", "scripts", "regression.py")
    real_run([sys.executable, script, "workflow", "--visibility", "public"], cwd=tmp, check=True, capture_output=True,
             env=dict(os.environ, LOOP_ROLE="worker", HOME=tmp, USERPROFILE=tmp))
    return open(os.path.join(tmp, ".github", "workflows", "regression.yml"), encoding="utf-8", newline="").read().replace("\r\n", NL)


def live(text, event, ref):
    """What the step's own L expression gives for that event and ref."""
    expr = re.search(r"^\s+L: \$\{\{ (.*?) \}\}$", text, re.M).group(1)
    expr = expr.replace("github.ref", repr(ref)).replace("github.event_name", repr(event)).replace("&&", " and ")
    return eval(expr) or ""


def run(text, event, ref, gh, passing=False):
    """The inline block of that workflow text, run on a row that fails (or passes) with the L it gets; its output."""
    block = re.search(r"python3 - (\$L )?<<'PY'\n(.*?)\n\s+PY\n", text, re.S).group(2)
    block = NL.join(line[10:] for line in block.split(NL))
    flag = live(text, event, ref)
    out, saved = io.StringIO(), (dict(os.environ), sys.argv, os.getcwd())
    with tempfile.TemporaryDirectory() as tmp:
        row = ["row1", "land", 'python3 -c "raise SystemExit(%d)"' % (0 if passing else 1), "REG-5", "2026-11-13", "A row.", "criterion", ""]
        os.makedirs(os.path.join(tmp, ".loop"))
        open(os.path.join(tmp, ".loop", "regression.tsv"), "w").write(HEAD + TAB.join(row) + NL)
        os.environ.update({"GH_TOKEN": "token", "LOOP_ROLE": "worker", "HOME": tmp, "USERPROFILE": tmp, "REGRESSION_TARGET": "land",
                           "REGRESSION_RESULTS": os.path.join(tmp, "res.tsv")})
        sys.argv = ["ci"] + ([flag] if flag else [])
        subprocess.run = gh
        os.chdir(tmp)
        try:
            with contextlib.redirect_stdout(out):
                try:
                    exec(compile(block, "ci-block", "exec"), {"__name__": "__main__"})
                except SystemExit:
                    pass
        finally:
            subprocess.run = real_run
            os.chdir(saved[2])
            os.environ.clear()
            os.environ.update(saved[0])
            sys.argv = saved[1]
    return out.getvalue()


with tempfile.TemporaryDirectory() as tmp:
    yml = write_yml(tmp)
MAIN = "refs/heads/main"
print("== done line 1: main's push, schedule and dispatch runs file")
for event in ("push", "schedule", "workflow_dispatch"):
    gh = Gh([])
    out = run(yml, event, MAIN, gh)
    check(len(gh.creates()) == 1 and "WOULD" not in out, "a failing row on a %s run on main opens one issue (%s)" % (event, len(gh.creates())))
    check(bool(gh.issues) and "<!-- loop-regression row1" in gh.issues[0]["body"] and "regression" in [x["name"] for x in gh.issues[0]["labels"]],
          "the issue carries the regression marker in its body and the regression label")
gh = Gh([])
run(yml, "push", MAIN, gh)
run(yml, "push", MAIN, gh)
check(len(gh.creates()) == 1 and len([i for i in gh.issues if i["state"] == "OPEN"]) == 1, "a second failing run updates that issue and opens no second")
run(yml, "push", MAIN, gh, passing=True)
check([i["state"] for i in gh.issues] == ["CLOSED"], "a row that passes again gets its issue closed")

print("== done line 2: a pull request run and a local run file none")
gh = Gh([])
out = run(yml, "pull_request", "refs/pull/1/merge", gh)
check(not gh.creates() and "WOULD" in out, "a pull request ref gets no --live and files nothing")
gh = Gh([])
run(yml, "push", "refs/heads/other", gh)
check(not gh.creates(), "a run off main files nothing")
check(not re.search(r"^  pull_request", yml, re.M), "regression.yml has no pull_request trigger")
gh = Gh([])
out = run(yml.replace("L: ${{", "L: ${{ False and ", 1), "push", MAIN, gh)
check(not gh.creates() and "WOULD" in out, "a run without --live (a local run) files none (unchanged)")

print("== done line 3: issues: write on the regression job only, nothing added")
top, jobs = yml.split(NL + "jobs:" + NL, 1)
parts = re.split(NL + "  (?=[a-z-]+:" + NL + "    )", jobs)
perm = {p.split(":", 1)[0].strip(): re.search(r"    permissions:\n((?:      .+\n)+)", p + NL) for p in parts}
check(re.search(r"^permissions:\n  contents: read\n(?!  )", top, re.M) is not None, "the workflow level grants contents: read and nothing else")
check(perm.get("regression") is not None and perm["regression"].group(1) == "      contents: read\n      issues: write\n      pull-requests: read\n",
      "the regression job grants exactly contents read, issues write, pull-requests read")
check(perm.get("summary") is not None and "issues: write" in perm["summary"].group(1), "the summary job keeps its own block")
check(not perm.get("matrix-smoke"), "matrix-smoke has no permissions block")
check("secrets." not in yml.replace("secrets.GITHUB_TOKEN", ""), "the workflow uses no secret but its own token")

print("== done line 4: the old text printed WOULD and filed nothing (seen red)")
old = yml.replace("github.ref == 'refs/heads/main' && '--live'", "github.ref == 'refs/heads/main' && github.event_name != 'push' && '--live'")
gh = Gh([])
out = run(old, "push", MAIN, gh)
check(old != yml and not gh.creates() and "WOULD" in out, "the old push-dry text prints WOULD and files nothing")
check("event_name != 'push'" not in yml, "the written workflow has no push exclusion")
print("ALL PASS" if not failed else "%d FAILED" % len(failed))
sys.exit(1 if failed else 0)
PYTHON_TOY
