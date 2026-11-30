#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/outcomes.py skills/workflow-delivery/scripts/ruled.py skills/workflow-delivery/scripts/decisions.py 
"""A pr-diff finding of the class "a test loosened or deleted" (v110-gate-hygiene, done line 6): an owner-approved not-taken has a close path.
finding-close --how not-taken --record Cnnn closes it when the console record's answer is ONLY `APPROVES <slug> <file>` for one of the finding's own
files, and files the later-goal line; with no record, a record for another goal or file, or an owner-words record, it is refused, naming the part; a
pr-diff finding of any other class still closes only by drop or stop. Throwaway repo, its own home, a FIXTURE console file; no network, no --live."""
import json
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-delivery", "scripts"))
home = tempfile.mkdtemp()
open(os.path.join(home, "names"), "w").write("zz-dummy-private-name\n")
os.environ.update(HOME=home, USERPROFILE=home, GIT_CONFIG_NOSYSTEM="1", LOOP_PRIVATE_NAMES=os.path.join(home, "names"),
                  GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
for gone in [k for k in os.environ if k.startswith("LOOP_SESSION")] + ["LOOP_ROLE", "LOOP_OPERATION_SESSION", "LOOP_CONSOLE_RECORDS"]:
    os.environ.pop(gone, None)
tmp = os.path.join(home, "repo")
subprocess.run(["git", "init", "-q", "-b", "main", tmp], check=True)
runs = os.path.join(tmp, ".git", "loop", "runs")
os.makedirs(runs)
failed = []
MARK = "SECRETMARK"


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


def sh(*args):
    return subprocess.run(["git", "-C", tmp] + list(args), capture_output=True, text=True, check=True).stdout.strip()


def commit(rel, text, message="c"):
    os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
    open(os.path.join(tmp, rel), "w").write(text)
    sh("add", rel)
    sh("commit", "-qm", message)


import decisions  # noqa: E402
import dlf  # noqa: E402
import fit  # noqa: E402

dlf.file_line = lambda top, r, slug, rel, stop, subject, occ, what, words, rec: ("%s-%s" % (slug, stop), "")
dlf.retry = lambda *a: []
try:
    import outcomes
except ImportError as error:
    print("FAIL: outcomes.py is missing: %s" % error)
    sys.exit(1)

commit(".loop/config.json", json.dumps({"base": "main", "one_review": True}))
commit(".loop/regression.tsv", "# id\tlevel\tcommand\tgoal\tseen_red\tdescription\tcategory\tlink\nold-row\tland\ttrue\tD\t2026-01-01\tGiven x\tcriterion\t\n")
commit("tools/clean.sh", "echo start\n")
TESTS = ["n", "p", "c", "a", "b", "q", "z", "t", "u"]
for t in TESTS:
    commit("dev/toy/test-%s.sh" % t, "check one\ncheck two\ncheck three\n")
sh("update-ref", "refs/remotes/origin/main", "main")
verdict = os.path.join(home, "verdict.txt")
open(verdict, "w").write("looked at the change\nVERDICT: FIXED\n")
bad_verdict = os.path.join(home, "bad.txt")
open(bad_verdict, "w").write("VERDICT: NOT FIXED\n")


def rec(slug):
    return json.load(open(os.path.join(runs, slug + ".json")))


def scenario(slug, tests, extra=None):
    """A branch of its own that loosens each of these tests; returns {test: finding number}, the row and the reader ready."""
    sh("switch", "-q", "-c", "loop/" + slug, "main")
    state = {"slug": slug, "goal": slug, "status": "running", "step": "build", "branch": "loop/" + slug, "flow": {}, "log": [],
             "worktree": tmp, "touches": ["dev/toy"], "one_review": {"at": "t"}, "start_answer": {"record": "o1", "verdict": "approve", "items": []}}
    json.dump(state, open(os.path.join(runs, slug + ".json"), "w"))
    decisions.create(runs, slug, by="t")
    for t in tests:
        commit("dev/toy/test-%s.sh" % t, "check one\ncheck two\n", "loosen %s" % t)
    outcomes.blockers(tmp, runs, rec(slug), "origin/main", "HEAD")
    found = {}
    for e in decisions.entries(runs, slug):
        if e["kind"] == "finding" and e["files"]:
            found[os.path.basename(e["files"][0])[5:-3]] = e["n"]
    for t in tests:
        commit("dev/toy/test-%s.sh" % t, "check one\n", "loosen %s more" % t)
    first = found[tests[0]]
    text = open(os.path.join(tmp, ".loop/regression.tsv")).read()
    commit(".loop/regression.tsv", text + "fix-%s\tland\ttrue\tD\t2026-02-02\tGiven a ruled test, then it holds\tdefect\tfinding:%s:%d\n" % (slug, slug, first))
    return found


def go(slug, number, record, files=(), reader=None, how="fix"):
    """The refusal text of one finding-close, or "" when it closed; the old code, which has no --record, gives its own TypeError."""
    try:
        outcomes.close(tmp, runs, rec(slug), number, how, "ruled", list(files), "origin/main", "operation", row="fix-" + slug,
                       reader=reader or verdict, record=record)
    except SystemExit as stop:
        return str(stop.code)
    except TypeError as error:
        return "TypeError: %s" % error
    return ""


def console(lines, mode=0o600, raw=None):
    path = os.path.join(home, "console-fixture.txt")
    with open(path, "wb") as handle:
        handle.write(raw if raw is not None else ("\n".join(lines) + "\n").encode())
    os.chmod(path, mode)
    os.environ["LOOP_CONSOLE_RECORDS"] = path


def refuses(got, part, tag):
    check(part in got and MARK not in got, "%s: refused naming %r (text: %s)" % (tag, part, got[:110]))



def notaken(slug, number, record, how="not-taken", files=()):
    try:
        outcomes.close(tmp, runs, rec(slug), number, how, "not taken", list(files), "origin/main", "operation", record=record)
    except SystemExit as stop:
        return str(stop.code)
    return ""


S, F = "nt-1", "dev/toy/test-n.sh"
found = scenario(S, ["n", "p"])
n, p = found["n"], found["p"]
TOK = "APPROVES %s %s" % (S, F)
os.environ.pop("LOOP_CONSOLE_RECORDS", None)
check("not an asked action" in notaken(S, n, ""), "a pr-diff tests finding with no record is still refused: %s" % notaken(S, n, "")[:100])
console(["C1 | 10:00 | q | %s | rests on o1 | none" % TOK, "C2 | 10:01 | q | APPROVES other-goal %s | r | n" % F,
         "C3 | 10:02 | q | APPROVES %s dev/toy/other.sh | r | n" % S, "C4 | 10:03 | q | ANSWERED yes, %s | r | n" % TOK])
refuses(notaken(S, n, "x1"), "--record is a console id", "a bad id shape")
refuses(notaken(S, n, "o5"), "pending owner item 194", "an owner-words record")
refuses(notaken(S, n, "C2"), "a token for another goal", "a record for another goal")
refuses(notaken(S, n, "C3"), "no APPROVES token for this goal and dev/toy/test-n.sh", "a record for another file")
refuses(notaken(S, n, "C4"), "the answer is not only APPROVES tokens", "a record with words around the token")
check(notaken(S, n, "C1", how="fix").startswith("REFUSED"), "--record with --how fix is the ruled-fix path, which still needs its row and reader")
refuses(notaken(S, n, "C1", files=["dev/toy/test-p.sh"]), "is not one of the finding's own files", "a --files not among the finding's own")
check(notaken(S, n, "C1") == "", "an approving console record closes the pr-diff tests finding as not taken")
check(any(e.get("how") == "not-taken" and e.get("finding") == n for e in decisions.entries(runs, S)), "the close is in the ledger as not-taken")
check(MARK not in json.dumps(decisions.entries(runs, S)), "no record text reaches the ledger")
check([e.get("record") for e in decisions.entries(runs, S) if e.get("how") == "not-taken"] == ["C1"], "the close entry carries the record id")
left = [b for b in outcomes.blockers(tmp, runs, rec(S), "origin/main", "HEAD") if "open again" in str(b)]
check(not left, "after the approved close the finding is not open again, so the goal can reach its pull request: %s" % str(left)[:100])
commit("dev/toy/test-n.sh", "check one\ncheck two\n", "a later edit of the not-taken file")
check(not [b for b in outcomes.blockers(tmp, runs, rec(S), "origin/main", "HEAD") if "open again" in str(b)], "a not-taken close with a record stays closed after a later edit (nothing was changed, so nothing is re-checked)")
# a pr-diff finding of another class is not released by a record
other = "nt-2"
sh("switch", "-q", "-c", "loop/" + other, "main")
json.dump({"slug": other, "goal": other, "status": "running", "step": "build", "branch": "loop/" + other, "flow": {}, "log": [], "worktree": tmp, "touches": ["tools"],
           "one_review": {"at": "t"}, "start_answer": {"record": "o1", "verdict": "approve", "items": []}}, open(os.path.join(runs, other + ".json"), "w"))
decisions.create(runs, other, by="t")
commit("tools/x.sh", 'rm -rf "$HOME/backups"\n', "an added destructive command")
outcomes.blockers(tmp, runs, rec(other), "origin/main", "HEAD")
nums = [e["n"] for e in decisions.entries(runs, other) if e["kind"] == "finding"]
console(["C9 | 10:09 | q | APPROVES %s tools/x.sh | r | n" % other])
got = notaken(other, nums[0], "C9") if nums else "none opened"
check(got != "" and "closes only by drop or stop" in got or "not an asked action" in got, "a record does not release a pr-diff finding of another class: %s" % got[:100])
print("PASS: done line 6, an owner-approved not-taken for a pr-diff tests finding closes" if not failed else "FAIL: %d" % len(failed))
sys.exit(1 if failed else 0)
