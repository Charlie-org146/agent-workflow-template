#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/outcomes.py skills/workflow-delivery/scripts/ruled.py skills/workflow-delivery/scripts/goal.py skills/workflow-delivery/scripts/decisions.py skills/workflow-monitoring/scripts/auto.py
"""A ruled fix (v110-ruled-test-close-2): a finding of the class "a test loosened or deleted" matches by its path, so it
closes as fixed only with --record naming an approving owner-words record (who exactly operation, text starting approve) or
console record (answer starting ANSWERED), and a fresh reader's VERDICT: FIXED; every other path-matched class still closes
only by drop or stop. A throwaway repo with its own home and a FIXTURE console file in it; the real ledger and the real console
file are never touched; no network, no --live. On the old code every case below prints its own FAIL."""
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
auto = fit.monitor("auto", True)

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


def words(rows):
    """Owner-words ledger rows: (id, who, text) lines in the throwaway repo's own ledger."""
    path = auto.owner_words_path(tmp)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        for ident, who, text in rows:
            handle.write("%s\t2026-11-30T00:00:00Z\t%s\t%s\t\n" % (ident, who, json.dumps(text)))


def console(lines, mode=0o600, raw=None):
    path = os.path.join(home, "console-fixture.txt")
    with open(path, "wb") as handle:
        handle.write(raw if raw is not None else ("\n".join(lines) + "\n").encode())
    os.chmod(path, mode)
    os.environ["LOOP_CONSOLE_RECORDS"] = path


def refuses(got, part, tag):
    check(part in got and MARK not in got, "%s: refused naming %r (text: %s)" % (tag, part, got[:110]))


# --- the negatives: one open finding of a loosened test, a valid row with a red run and a FIXED reader, so only the record can refuse
S, F = "rt-2", "dev/toy/test-n.sh"
found = scenario(S, ["n"])
n = found["n"]
words([("o1", "operation", "approve %s %s" % (S, F)),
       ("o2", "operation-top", "approve %s %s" % (S, F)),
       ("o3", "operation-top:delegated:TD1:DOC-2:r1", "approve %s %s" % (S, F)),
       ("o4", "operation", "do NOT approve %s %s %s" % (S, F, MARK)),
       ("o5", "operation", "approver %s %s" % (S, F)),
       ("o6", "operation", "disapprove %s %s" % (S, F)),
       ("o7", "operation", "approve %s %s but do NOT touch it" % (S, F)),
       ("o8", "operation", "approve rt %s" % F),
       ("o9", "operation", "approve %s dev/toy/other.sh" % S),
       ("o10", "operation", "approve %s dev/toy/test-n.sh.bak" % S),
       ("o11", "operation", "approve %s old/dev/toy/test-n.sh" % S),
       ("o12", "operation", "approve %s %s, hold off until the rerun" % (S, F)),
       ("o13", "operation", "approval of %s %s" % (S, F)),
       ("o123", "operation", "approve %s %s" % (S, F)),
       ("o20", "operation", "approve %s %s" % (S, F)), ("o20", "operation", "approve %s %s" % (S, F)),
       ("o30", "operation", "approve %s-20 %s" % (S, F))])
refuses(go(S, n, ""), "--record naming an approving record", "no --record")
for bad in ("x1", "O5", "oabc", "o", "C", "o1 ", "../o1"):
    refuses(go(S, n, bad), "--record is an owner-words id", "bad id shape %r" % bad)
refuses(go(S, n, "o999"), "not in the owner-words ledger exactly once", "an id not in the ledger")
refuses(go(S, n, "o12x"), "--record is an owner-words id", "an id with a tail")
refuses(go(S, n, "o20"), "not in the owner-words ledger exactly once", "the same id twice")
refuses(go(S, n, "o2"), "not the owner's own words", "a relay row, who operation-top")
refuses(go(S, n, "o3"), "not the owner's own words", "a delegated row, who operation-top:delegated")
for ident, why in (("o4", "do NOT approve"), ("o5", "approver"), ("o6", "disapprove"), ("o7", "but do NOT touch"), ("o12", "hold off"), ("o13", "approval")):
    refuses(go(S, n, ident), "does not approve", "a row that says %s" % why)
refuses(go(S, n, "o8"), "does not name this goal", "a row naming only the old slug rt")
refuses(go(S, n, "o30"), "does not name this goal", "a row naming rt-2-20, not rt-2")
refuses(go(S, n, "o9"), "does not name dev/toy/test-n.sh", "a row naming no file of the finding")
refuses(go(S, n, "o10"), "does not name dev/toy/test-n.sh", "a row naming test-n.sh.bak")
refuses(go(S, n, "o11"), "does not name dev/toy/test-n.sh", "a row naming old/dev/toy/test-n.sh")
refuses(go(S, n, "o1", reader=bad_verdict), "not VERDICT: FIXED", "a good record with a reader that is not FIXED")
words([("o1", "operation", "approve %s %s" % (S, F))])
os.environ.pop("LOOP_CONSOLE_RECORDS", None)
refuses(go(S, n, "C1"), "LOOP_CONSOLE_RECORDS is not set", "a console id with the env unset")
Q = "close %s for %s?" % (F, S)
R = "ANSWERED yes, go on %s %s" % (S, F)
console(["C1 | 10:00 | %s | %s | rests on o1 | none" % (Q, R),
         "C2 | 10:01 | %s | ANSWERED no, keep the test %s %s %s | rests on o1 | none" % (Q, S, F, MARK),
         "C3 | 10:02 | ship the board? | ANSWERED yes | rests on %s %s | none" % (S, F),
         "C4 | 10:03 | %s | %s | r | n" % (Q, R), "C4 | 10:04 | %s | %s | r | n" % (Q, R),
         "C5 | 10:05 | %s | %s | r | n | extra %s" % (Q, R, MARK),
         "C6 | 10:06 | %s | yes, go on %s %s | r | n" % (Q, S, F),
         "C7 | 10:07 | %s | ANSWEREDX yes %s %s | r | n" % (Q, S, F),
         "C8 | 10:08 | %s | ANSWERED yes %s %s, but hold the merge | r | n" % (Q, S, F),
         "C9 | 10:09 | %s | ANSWERED yes %s %s, won’t it break? | r | n" % (Q, S, F),
         "C10 | 10:10 | close dev/toy/test-n.sh for rt?  | ANSWERED yes, rt %s | r | n" % F,
         "C21 | 10:21 | q | APPROVES rt-3 %s | r | n" % F,
         "C22 | 10:22 | q | APPROVES %s dev/toy/other.sh | r | n" % S,
         "C23 | 10:23 | q | ANSWERED yes %s %s; APPROVES %s dev/toy/other.sh | r | n" % (S, F, S),
         "C24 | 10:24 | %s | ANSWERED yes, go on %s | r | n" % (Q, S)])
refuses(go(S, n, "C2"), "does not approve", "a console answer ANSWERED no")
refuses(go(S, n, "C3"), "does not name this goal", "a console line naming goal and file only in rests on")
refuses(go(S, n, "C4"), "not in the console records exactly once", "a console id twice")
refuses(go(S, n, "C5"), "not a console line of six fields", "a console line with a seventh field")
refuses(go(S, n, "C6"), "does not approve", "a console answer that does not start ANSWERED")
refuses(go(S, n, "C7"), "does not approve", "ANSWEREDX")
refuses(go(S, n, "C8"), "does not approve", "a console answer with hold")
refuses(go(S, n, "C9"), "does not approve", "a console answer with won’t (curly apostrophe)")
refuses(go(S, n, "C10"), "does not name this goal", "a console line naming only the old slug")
refuses(go(S, n, "C21"), "does not name this goal", "a token naming a different goal")
refuses(go(S, n, "C22"), "does not name dev/toy/test-n.sh", "a token naming a different file")
refuses(go(S, n, "C23"), "no APPROVES token for this goal", "plain names plus a token for another file: the token path rules")
refuses(go(S, n, "C24"), "does not name dev/toy/test-n.sh", "a console answer naming the goal but not the file (the question names it)")
refuses(go(S, n, "C11"), "not in the console records exactly once", "a console id that is not there")
console(["C1 | 10:00 | %s | %s | r | n" % (Q, R)], mode=0o666)
refuses(go(S, n, "C1"), "not private to this user", "a world-writable console file")
console([], raw=b"\xff\xfe junk\nC1 | 10:00 | %s | ANSWERED no %s %s %s \xff | r | n\n" % (Q.encode(), S.encode(), F.encode(), MARK.encode()), mode=0o600)
refuses(go(S, n, "C1"), "does not approve", "a console file with a non-UTF-8 byte neither crashes nor leaks its text")
os.environ["LOOP_CONSOLE_RECORDS"] = os.path.join(home, "no-such-file")
refuses(go(S, n, "C1"), "the file can't be read", "a console file that is missing")
os.environ.pop("LOOP_CONSOLE_RECORDS", None)
check("goes only with --how fix" in go(S, n, "o1", how="drop"), "--record goes only with --how fix")
import ruled  # noqa: E402,F401  (the lookarounds, directly)
check(ruled.names_file("approve rt-2 for dev/toy/test-n.sh.", F) and ruled.names_goal("approve rt-2.", S)
      and not ruled.names_goal("approve rt-2.1 x", S), "a record that ends with a full stop still names the goal and the file")

# --- the positives: an owner record and a console record each close a fix and are recorded by id only
P = "rt-p"
found = scenario(P, ["p"])
words([("o1", "operation", "approve %s dev/toy/test-p.sh." % P)])
got = go(P, found["p"], "o1")
check(got == "", "an owner record that names the goal and the file closes the fix: %s" % got[:90])
closes = [e for e in decisions.entries(runs, P) if e["kind"] == "close"]
check(closes and closes[-1].get("record") == "o1" and closes[-1]["how"] == "fix" and MARK not in json.dumps(closes[-1]),
      "the close records the id o1 and no record text: %s" % (closes[-1:] or "no close"))
C = "rt-c"
found = scenario(C, ["c"])
console(["C7 | 11:00 | close dev/toy/test-c.sh for %s? | ANSWERED yes, go on %s dev/toy/test-c.sh | rests on o1 | none" % (C, C)])
got = go(C, found["c"], "C7")
check(got == "", "a console record that names the goal and the file closes the fix: %s" % got[:90])
closes = [e for e in decisions.entries(runs, C) if e["kind"] == "close"]
check(closes and closes[-1].get("record") == "C7" and "ANSWERED" not in json.dumps(closes[-1]), "the close records the id C7 and none of its text: %s" % (closes[-1:] or "no close"))
os.environ.pop("LOOP_CONSOLE_RECORDS", None)

# --- --files cannot launder a second test, and a reopened fix still wants the finding's own files named
A = "rt-a"
found = scenario(A, ["a", "b"])
words([("o1", "operation", "approve %s dev/toy/test-a.sh" % A), ("o2", "operation", "approve %s dev/toy/test-b.sh" % A),
       ("o3", "operation", "approve %s dev/toy/test-a.sh dev/toy/test-b.sh" % A)])
refuses(go(A, found["a"], "o1", files=["dev/toy/test-b.sh"]), "does not name dev/toy/test-b.sh", "a --files addition the record does not name")
got = go(A, found["a"], "o3", files=["dev/toy/test-b.sh"])
check(got == "", "a record naming both files closes with the addition: %s" % got[:90])
item = outcomes.findings(decisions.entries(runs, A))[1].get(found["a"], {})
check(item.get("orig") == ["dev/toy/test-a.sh"] and "dev/toy/test-b.sh" in item.get("files", []), "findings() keeps the original files apart from the additions: %s" % item.get("orig"))
commit("dev/toy/test-a.sh", "check one\ncheck zero\n", "the file changes again")
check(any("open again" in x for x in outcomes.blockers(tmp, runs, rec(A), "origin/main", "HEAD")), "a later change of the file opens the ruled fix again")
refuses(go(A, found["a"], "o2"), "does not name dev/toy/test-a.sh", "after the reopen a record naming only the addition")

# --- the exact token: APPROVES <slug> <file>, one per file
T = "rt-t"
found = scenario(T, ["t", "u"])
console(["C30 | 12:00 | q | APPROVES %s dev/toy/test-t.sh | r | n" % T,
         "C31 | 12:01 | q | APPROVES %s dev/toy/test-t.sh; APPROVES %s dev/toy/test-u.sh | r | n" % (T, T)])
refuses(go(T, found["t"], "C30", files=["dev/toy/test-u.sh"]), "does not name dev/toy/test-u.sh", "a missing file token")
got = go(T, found["t"], "C31", files=["dev/toy/test-u.sh"])
check(got == "", "an exact APPROVES token per file closes the fix: %s" % got[:90])
os.environ.pop("LOOP_CONSOLE_RECORDS", None)

# --- every other path-matched class still closes only by drop or stop
K = "rt-k"
sh("switch", "-q", "-c", "loop/" + K, "main")
json.dump({"slug": K, "goal": K, "status": "running", "step": "build", "branch": "loop/" + K, "flow": {}, "log": [], "worktree": tmp,
           "touches": ["tools"], "one_review": {"at": "t"}, "start_answer": {"record": "o1", "verdict": "approve", "items": []}}, open(os.path.join(runs, K + ".json"), "w"))
decisions.create(runs, K, by="t")
commit("tools/clean.sh", 'echo start\nrm -rf "$HOME/x"\n', "risky")
outcomes.blockers(tmp, runs, rec(K), "origin/main", "HEAD")
k = [e["n"] for e in decisions.entries(runs, K) if e["kind"] == "finding"][-1]
commit("tools/clean.sh", 'echo start\nrm -rf "$HOME/x/cache"\n', "narrower, still destructive")
text = open(os.path.join(tmp, ".loop/regression.tsv")).read()
commit(".loop/regression.tsv", text + "fix-%s\tland\ttrue\tD\t2026-02-02\tGiven a safe clean, then nothing is removed\tdefect\tfinding:%s:%d\n" % (K, K, k))
words([("o1", "operation", "approve %s tools/clean.sh" % K)])
got = go(K, k, "o1")
check("a class that matches by its path closes only by drop or stop" in got, "another path-matched class still closes only by drop or stop, with a record too: %s" % got[:120])

# --- the command takes the argument
help_text = subprocess.run([sys.executable, os.path.join(root, "skills", "workflow-delivery", "scripts", "goal.py"), "finding-close", "--help"],
                           capture_output=True, text=True, env=dict(os.environ, LOOP_ROLE="")).stdout
check("--record" in help_text, "goal.py finding-close takes --record")
print("ALL PASS" if not failed else "%d FAILED" % len(failed))
sys.exit(1 if failed else 0)
