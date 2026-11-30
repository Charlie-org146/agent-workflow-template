#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/outcomes.py skills/workflow-delivery/scripts/ruled.py skills/workflow-delivery/scripts/goal.py skills/workflow-delivery/scripts/decisions.py 
"""A ruled fix (v110-ruled-test-close-2): a finding of the class "a test loosened or deleted" matches by its path, so it
closes as fixed only with --record naming a console record whose answer holds the exact token APPROVES <slug> <file> for each
file that still matches, and a fresh reader's VERDICT: FIXED; an owner-words record is refused (owner item 194 is pending);
every other path-matched class still closes only by drop or stop. A throwaway repo with its own home and a FIXTURE console file in it; the real ledger and the real console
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


# --- the negatives: one open finding of a loosened test, a valid row with a red run and a FIXED reader, so only the record can refuse
S, F = "rt-2", "dev/toy/test-n.sh"
found = scenario(S, ["n"])
n = found["n"]
TOK = "APPROVES %s %s" % (S, F)
os.environ.pop("LOOP_CONSOLE_RECORDS", None)
refuses(go(S, n, ""), "--record naming an approving record", "no --record")
for bad in ("x1", "O5", "Cabc", "C", "C1 ", "../C1", "o", "oabc"):
    refuses(go(S, n, bad), "--record is a console id", "bad id shape %r" % bad)
for ident in ("o1", "o999", "o123"):
    refuses(go(S, n, ident), "pending owner item 194", "an owner-words record %s is refused as a fix approval" % ident)
refuses(go(S, n, "C1"), "LOOP_CONSOLE_RECORDS is not set", "a console id with the env unset")
console(["C1 | 10:00 | q | %s | rests on o1 | none" % TOK,
         "C2 | 10:01 | q | ANSWERED yes, go on %s %s | r | n" % (S, F),
         "C3 | 10:02 | q | ANSWERED keep the test as is, %s %s %s | r | n" % (S, F, MARK),
         "C4 | 10:03 | q | %s | r | n" % TOK, "C4 | 10:04 | q | %s | r | n" % TOK,
         "C5 | 10:05 | q | %s | r | n | extra %s" % (TOK, MARK),
         "C6 | 10:06 | %s | ANSWERED yes | rests on %s | n" % (TOK, TOK),
         "C7 | 10:07 | q | APPROVES rt-3 %s | r | n" % F,
         "C8 | 10:08 | q | APPROVES rt %s | r | n" % F,
         "C9 | 10:09 | q | APPROVES %s-20 %s | r | n" % (S, F),
         "C10 | 10:10 | q | APPROVES %s dev/toy/other.sh | r | n" % S,
         "C11 | 10:11 | q | APPROVES  %s %s | r | n" % (S, F),
         "C12 | 10:12 | q | approves %s %s | r | n" % (S, F),
         "C13 | 10:13 | q | APPROVES %s %s.bak | r | n" % (S, F),
         "C14 | 10:14 | q | APPROVES %s old/%s | r | n" % (S, F),
         "C15 | 10:15 | q | ANSWERED yes; %s dev/toy/test-n.sh | r | n" % S,
         "C50 | 10:50 | q | %s | r | n" % TOK,
         "C60 | 10:60 | q | NOT %s | r | n" % TOK, "C61 | 10:61 | q | do not %s | r | n" % TOK, "C62 | 10:62 | q | x%s | r | n" % TOK,
         "C63 | 10:63 | q | %s because it was reviewed | r | n" % TOK, "C64 | 10:64 | q | %s; and more | r | n" % TOK,
         "C65 | 10:65 | q | reviewed: %s | r | n" % TOK, "C66 | 10:66 | q | %s; | r | n" % TOK,
         "C67 | 10:67 | q | %s and also %s | r | n" % (TOK, TOK),
         "C68 | 10:68 | q | %s only if CI passes | r | n" % TOK])
refuses(go(S, n, "C2"), "not only APPROVES tokens", "a bare ANSWERED that names the goal and file")
refuses(go(S, n, "C3"), "not only APPROVES tokens", "ANSWERED keep the test as is, goal and file named")
refuses(go(S, n, "C4"), "not in the console records exactly once", "a console id twice")
refuses(go(S, n, "C5"), "not a console line of six fields", "a console line with a seventh field")
refuses(go(S, n, "C6"), "not only APPROVES tokens", "the token only in the question and rests-on fields, not the answer")
NOTOK = "no APPROVES token for this goal and dev/toy/test-n.sh"
for ident, why, part in (("C7", "another slug rt-3", "token for another goal"), ("C8", "the old slug rt", "token for another goal"),
                         ("C9", "rt-2-20", "token for another goal"), ("C10", "another file", NOTOK), ("C11", "two spaces", "not only APPROVES tokens"),
                         ("C12", "lower case approves", "not only APPROVES tokens"), ("C13", "test-n.sh.bak", NOTOK), ("C14", "old/dev/toy/test-n.sh", NOTOK),
                         ("C15", "plain names, no token", "not only APPROVES tokens"),
                         ("C60", "NOT before the token", "not only APPROVES tokens"), ("C61", "do not before the token", "not only APPROVES tokens"),
                         ("C62", "xAPPROVES (no boundary before the token)", "not only APPROVES tokens"),
                         ("C63", "text after the token", "not only APPROVES tokens"), ("C64", "text after the last token", "not only APPROVES tokens"),
                         ("C65", "text before the token", "not only APPROVES tokens"), ("C66", "a trailing separator", "not only APPROVES tokens"),
                         ("C67", "text between the tokens", "not only APPROVES tokens"),
                         ("C68", "trailing words: only if CI passes", "not only APPROVES tokens")):
    refuses(go(S, n, ident), part, "a console answer with %s" % why)
refuses(go(S, n, "C16"), "not in the console records exactly once", "a console id that is not there")
refuses(go(S, n, "C50", reader=bad_verdict), "not VERDICT: FIXED", "an exact token with a reader that is not FIXED")
console(["C1 | 10:00 | q | %s | r | n" % TOK], mode=0o666)
refuses(go(S, n, "C1"), "not private to this user", "a world-writable console file")
console(["C1 | 10:00 | q | %s | r | n" % TOK], mode=0o600)
saved_getuid = os.getuid
del os.getuid  # a platform with no os.getuid (Windows): the owner check must fail closed, not pass open and not crash
try:
    try:
        got = go(S, n, "C1")
    except Exception as error:  # the old code: AttributeError
        got = "%s: %s" % (type(error).__name__, error)
finally:
    os.getuid = saved_getuid
refuses(got, "not private to this user", "no os.getuid on this platform: the owner check fails closed with the same line")
console([], raw=b"\xff\xfe junk\nC1 | 10:00 | q | ANSWERED no %s \xff | r | n\n" % MARK.encode(), mode=0o600)
refuses(go(S, n, "C1"), "not only APPROVES tokens", "a console file with a non-UTF-8 byte neither crashes nor leaks its text")
os.environ["LOOP_CONSOLE_RECORDS"] = os.path.join(home, "no-such-file")
refuses(go(S, n, "C1"), "the file can't be read", "a console file that is missing")
os.environ.pop("LOOP_CONSOLE_RECORDS", None)
check("goes only with --how fix" in go(S, n, "C50", how="drop"), "--record goes only with --how fix")
import ruled  # noqa: E402
check(ruled.parse("APPROVES a b; APPROVES a c") == [("a", "b"), ("a", "c")] and ruled.parse("APPROVES a b") == [("a", "b")]
      and all(ruled.parse(x) is None for x in ("NOT APPROVES a b", "do not APPROVES a b", "xAPPROVES a b", "APPROVES a b;", "APPROVES a b; ", "APPROVES a b and",
                                                 "APPROVES  a b", "approves a b", "APPROVES a", "APPROVES a b c", "", " APPROVES a b", "APPROVES a b;APPROVES a c")),
      "the answer parses only as APPROVES <slug> <file> tokens separated by '; ', ending after the last")
# the console's restated line (C599) still approves under the strict rule
line599 = "APPROVES v110-board-note dev/toy/test-mem-start-line.py; APPROVES v110-board-note .loop/regression.tsv"
console(["C599 | 09:00 | q | %s | r | n" % line599])
try:
    got599 = ruled.check(tmp, "v110-board-note", ["dev/toy/test-mem-start-line.py"], ["dev/toy/test-mem-start-line.py", ".loop/regression.tsv"], "C599")
except SystemExit as stop:
    got599 = str(stop.code)
check(got599 == "C599", "the console's restated line (two tokens) approves under the strict rule: %s" % got599)
os.environ.pop("LOOP_CONSOLE_RECORDS", None)

# --- the positive: the exact token closes a fix and the id alone is recorded
P = "rt-p"
found = scenario(P, ["p"])
console(["C7 | 11:00 | q | APPROVES %s dev/toy/test-p.sh | rests on o1 | none" % P])
got = go(P, found["p"], "C7")
check(got == "", "the exact APPROVES token for the goal and the file closes the fix: %s" % got[:90])
closes = [e for e in decisions.entries(runs, P) if e["kind"] == "close"]
check(closes and closes[-1].get("record") == "C7" and closes[-1]["how"] == "fix" and "APPROVES" not in json.dumps(closes[-1]),
      "the close records the id C7 and none of its text: %s" % (closes[-1:] or "no close"))
os.environ.pop("LOOP_CONSOLE_RECORDS", None)

# --- --files cannot launder a second test, and a reopened fix still wants the finding's own files named
A = "rt-a"
found = scenario(A, ["a", "b"])
console(["C1 | 12:00 | q | APPROVES %s dev/toy/test-a.sh | r | n" % A, "C2 | 12:01 | q | APPROVES %s dev/toy/test-b.sh | r | n" % A,
         "C3 | 12:02 | q | APPROVES %s dev/toy/test-a.sh; APPROVES %s dev/toy/test-b.sh | r | n" % (A, A)])
refuses(go(A, found["a"], "C1", files=["dev/toy/test-b.sh"]), "no APPROVES token for this goal and dev/toy/test-b.sh", "a --files addition the record does not name")
got = go(A, found["a"], "C3", files=["dev/toy/test-b.sh"])
check(got == "", "a record with a token per file closes with the addition: %s" % got[:90])
item = outcomes.findings(decisions.entries(runs, A))[1].get(found["a"], {})
check(item.get("orig") == ["dev/toy/test-a.sh"] and "dev/toy/test-b.sh" in item.get("files", []), "findings() keeps the original files apart from the additions: %s" % item.get("orig"))
commit("dev/toy/test-a.sh", "check one\ncheck zero\n", "the file changes again")
check(any("open again" in x for x in outcomes.blockers(tmp, runs, rec(A), "origin/main", "HEAD")), "a later change of the file opens the ruled fix again")
refuses(go(A, found["a"], "C2"), "no APPROVES token for this goal and dev/toy/test-a.sh", "after the reopen a record naming only the addition")
os.environ.pop("LOOP_CONSOLE_RECORDS", None)

# --- a ruled close takes only single files, never a directory, glob or pathspec
D = "rt-d"
found = scenario(D, ["a", "b"])
console(["C1 | 14:00 | q | APPROVES %s dev/toy/test-a.sh | r | n" % D, "C2 | 14:01 | q | APPROVES %s dev/toy/test-a.sh; APPROVES %s dev/toy | r | n" % (D, D),
         "C3 | 14:02 | q | APPROVES %s dev/toy/test-a.sh; APPROVES %s dev | r | n" % (D, D)])
for entry in ("dev/toy", "dev", "dev/toy/test-*.sh", "dev/toy/"):
    refuses(go(D, found["a"], "C1", files=[entry]), "is not one existing file", "--files %s is refused on a ruled close" % entry)
refuses(go(D, found["a"], "C2", files=["dev/toy"]), "is not one existing file", "a directory with a token of its own is refused too")
refuses(go(D, found["a"], "C3", files=["dev"]), "is not one existing file", "--files dev with a token for dev is refused")
refuses(go(D, found["a"], "C1", files=["dev/toy/test-b.sh"]), "no APPROVES token for this goal and dev/toy/test-b.sh", "a real second file still needs its own token")
os.environ.pop("LOOP_CONSOLE_RECORDS", None)

# --- a deleted test (a blob only at the merge base) is still one file, and still needs its own token
Z = "rt-z"
found = scenario(Z, ["z"])
sh("rm", "-q", "dev/toy/test-z.sh")
sh("commit", "-qm", "the test is deleted")
console(["C1 | 15:00 | q | APPROVES %s dev/toy/other.sh | r | n" % Z, "C2 | 15:01 | q | APPROVES %s dev/toy/test-z.sh | r | n" % Z])
refuses(go(Z, found["z"], "C1"), "no APPROVES token for this goal and dev/toy/test-z.sh", "a deleted test with no token of its own")
refuses(go(Z, found["z"], "C2", files=["dev/toy"]), "is not one existing file", "a directory is refused even beside a deleted test")
got = go(Z, found["z"], "C2")
check(got == "", "a deleted test passes the one-file check and closes with its own token: %s" % got[:90])
os.environ.pop("LOOP_CONSOLE_RECORDS", None)

# --- the exact token: one per file
T = "rt-t"
found = scenario(T, ["t", "u"])
console(["C30 | 12:00 | q | APPROVES %s dev/toy/test-t.sh | r | n" % T,
         "C31 | 12:01 | q | APPROVES %s dev/toy/test-t.sh; APPROVES %s dev/toy/test-u.sh | r | n" % (T, T)])
refuses(go(T, found["t"], "C30", files=["dev/toy/test-u.sh"]), "no APPROVES token for this goal and dev/toy/test-u.sh", "a missing file token")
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
console(["C1 | 13:00 | q | APPROVES %s tools/clean.sh | r | n" % K])
got = go(K, k, "o1")
check("a class that matches by its path closes only by drop or stop" in got, "another path-matched class still closes only by drop or stop, with a record too: %s" % got[:120])

# --- the command takes the argument
help_text = subprocess.run([sys.executable, os.path.join(root, "skills", "workflow-delivery", "scripts", "goal.py"), "finding-close", "--help"],
                           capture_output=True, text=True, env=dict(os.environ, LOOP_ROLE="")).stdout
check("--record" in help_text, "goal.py finding-close takes --record")
print("ALL PASS" if not failed else "%d FAILED" % len(failed))
sys.exit(1 if failed else 0)
