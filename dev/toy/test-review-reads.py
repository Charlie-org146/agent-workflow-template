#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-delivery/scripts/reads.py
"""v110-gate-hygiene, done lines 1 and 2: a plan or review reply's READ line and CHECK rows are kept; a merge whose CHECK row names a review is refused
(REVIEW_UNREAD, REVIEW_NOT_FULL, REVIEW_STALE) unless that review has a recorded read whose head still matches the branch's own files; a merge of main,
a docs restamp or a run record does not stale a read; a goal started before the check is not refused for a missing read. A throwaway repo; no network."""
import os
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-delivery", "scripts"))
sys.dont_write_bytecode = True
import reads  # noqa: E402

failed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if not ok:
        failed.append(text)


tmp = tempfile.mkdtemp(prefix="reads-")
env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)


def run(argv):
    done = subprocess.run(argv, cwd=tmp, capture_output=True, text=True, env=env)
    return done.returncode, done.stdout


def g(*a):
    return run(["git"] + list(a))[1].strip()


def commit(rel, text, msg):
    os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
    open(os.path.join(tmp, rel), "w").write(text)
    g("add", rel)
    g("commit", "-qm", msg)


g("init", "-q", "-b", "main")
commit("a.txt", "a\n", "base")
g("update-ref", "refs/remotes/origin/main", "main")
g("switch", "-q", "-c", "loop/x")
commit("src/work.py", "one\n", "work")
head1 = g("rev-parse", "HEAD")
rows = "CHECK: plan-review full 3\nCHECK: red-team full 2\n"
rrows = "CHECK: review full 2\n"  # the code review: its read goes stale when the branch's own files change
reply = rows + "READ: %s full\nDEPTH: full\nSTEP: done\n" % head1
rreply = rrows + "READ: %s full\n" % head1
state = {"slug": "x", "reads_from": 1}
reads.record(state, "plan", reply, "t0")
reads.record(state, "review", rreply, "t0")
check(state["read_checks"]["plan"] == ["plan-review full 3"] and state["reads"]["plan"][0]["head"] == head1 and state["reads"]["plan"][0]["full"], "the reply's CHECK rows and READ line are recorded: %s" % state["reads"]["plan"])
check(reads.bad_read(run, reply, "plan", 1) == "", "a READ line naming a commit HEAD contains is accepted")
check("not a commit that HEAD contains" in reads.bad_read(run, rows + "READ: %s full\n" % ("0" * 40), "plan", 1), "a sha that is not a commit is refused (READ_LINE)")
check("is not `READ:" in reads.bad_read(run, rows + "READ: %s full\n" % head1[:12], "plan", 1), "a short sha is refused, naming the shape")
check("no `READ:" in reads.bad_read(run, rows, "plan", 1), "a new goal's plan reply that names plan-review with no READ line is refused")
check(reads.bad_read(run, rows, "plan", None) == "", "a goal started before the check is not refused for a missing READ line")
check(reads.bad_read(run, "DEPTH: full\nSTEP: done\n", "plan", 1) == "", "a reply that names no review needs no READ line")
check(reads.review_gap(run, state, "origin/main", "HEAD") is None, "a recorded read at the head: no gap")
# bookkeeping and a merge of main do not stale it
commit(".loop/kept/x.tsv", "k\n", "kept")
commit("docs/wiki/Tests.md", "t\n", "wiki")
commit(".loop/regression-runs.tsv", "r\n", "runs")
g("switch", "-q", "main"); commit("other.txt", "o\n", "main moves"); g("update-ref", "refs/remotes/origin/main", "main"); g("switch", "-q", "loop/x")
g("merge", "-q", "--no-edit", "origin/main")
check(reads.review_gap(run, state, "origin/main", "HEAD") is None, "bookkeeping commits and a merge of main do not stale a read")
commit("src/work.py", "two\n", "the branch's own file changes")
gap = reads.review_gap(run, state, "origin/main", "HEAD")
check(gap and "review read %s" % head1[:7] in gap and "src/work.py" in gap and "(REVIEW_STALE)" in gap, "a change to the branch's own file stales the read, naming the review, the sha it read and the file: %s" % str(gap)[:120])
check("REVIEW_UNREAD" in (reads.review_gap(run, {"slug": "y", "reads_from": 1, "read_checks": {"review": ["review full 2"]}}, "origin/main", "HEAD") or ""), "a new goal whose CHECK row names a review with no recorded read is refused (REVIEW_UNREAD)")
check(reads.review_gap(run, {"slug": "z", "read_checks": {"review": ["review full 2"]}}, "origin/main", "HEAD") is None, "an old goal with no recorded read is not refused")
part = {"slug": "p", "reads_from": 1}
reads.record(part, "review", "CHECK: review full 2\nREAD: %s partial\n" % g("rev-parse", "HEAD"), "t1")
check("(REVIEW_NOT_FULL)" in (reads.review_gap(run, part, "origin/main", "HEAD") or ""), "a read recorded as partial is refused (REVIEW_NOT_FULL)")
old = {"slug": "o", "reads_from": 1}
reads.record(old, "plan", "CHECK: plan-review full 3\nREAD: %s full for %s\n" % (head1, head1[:7]), "t2")
check(old["reads_for"]["plan"][0]["for"] == head1[:7] and "reads" not in old, "a READ for an earlier commit is kept apart (reads_for) and is not the plan's current read")
# a file both sides changed: a clean merge of main does not stale a read; the tool's own bump and regen commits at pr do not either
g("switch", "-q", "main")
commit("shared.tsv", "top\nmiddle\nbottom\n", "shared on main")
g("update-ref", "refs/remotes/origin/main", "main")
g("switch", "-q", "-c", "loop/shared", "main")
commit("shared.tsv", "top\nmiddle\nbottom\nbranch row\n", "the branch appends")
sh = {"slug": "s", "reads_from": 1}
reads.record(sh, "review", rrows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t6")
g("switch", "-q", "main"); commit("shared.tsv", "main top\ntop\nmiddle\nbottom\n", "main edits the same file"); g("update-ref", "refs/remotes/origin/main", "main"); g("switch", "-q", "loop/shared")
g("merge", "-q", "--no-edit", "origin/main")
check("main top" in open(os.path.join(tmp, "shared.tsv")).read() and "<<<<" not in open(os.path.join(tmp, "shared.tsv")).read(), "(setup) main's edit of the shared file merges cleanly")
check(reads.review_gap(run, sh, "origin/main", "HEAD") is None, "a clean merge of main into a file the branch also changed does not stale a read")
commit("VERSION", "1.2.3\n", "Bump version to 1.2.3")
os.makedirs(os.path.join(tmp, ".loop"), exist_ok=True)
for f in ("CLAUDE.md", "AGENTS.md", ".loop/START.md"):
    open(os.path.join(tmp, f), "w").write("generated\n")
g("add", "CLAUDE.md", "AGENTS.md", ".loop/START.md"); g("commit", "-qm", "Regenerate START.md for shared")
check(reads.review_gap(run, sh, "origin/main", "HEAD") is None, "the tool's own VERSION bump and CLAUDE.md regen after the read do not stale it")
# the tool's own commits only: a hand edit of VERSION or CLAUDE.md, or a regen-worded commit that edits other files, stales the read
for fname, msg, extra in (("VERSION", "hand edit of the version", None), ("CLAUDE.md", "tweak the rules", None), ("CLAUDE.md", "Regenerate START.md for shared", ".loop/kept/other.tsv")):
    hand = {"slug": "h", "reads_from": 1}
    reads.record(hand, "review", rrows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t7")
    if extra:
        os.makedirs(os.path.dirname(os.path.join(tmp, extra)), exist_ok=True)
        open(os.path.join(tmp, extra), "w").write("x\n"); g("add", extra)
    commit(fname, open(os.path.join(tmp, fname)).read() + "edited by hand\n", msg)
    check("(REVIEW_STALE)" in (reads.review_gap(run, hand, "origin/main", "HEAD") or ""), "%s edited in a commit worded %r%s stales a read" % (fname, msg, " that also edits another file" if extra else ""))
commit("shared.tsv", open(os.path.join(tmp, "shared.tsv")).read() + "another branch row\n", "the branch changes it again")
check("(REVIEW_STALE)" in (reads.review_gap(run, sh, "origin/main", "HEAD") or ""), "a later commit of the branch's own to that file does stale it")
# main lands its own commit on VERSION after the read, the branch merges it, then pr makes the honest bump: not stale
g("switch", "-q", "main"); commit("VERSION", "1.0.0\n", "start version"); g("update-ref", "refs/remotes/origin/main", "main")
g("switch", "-q", "-c", "loop/ver", "main"); commit("src/ver.py", "v\n", "work")
mv = {"slug": "m", "reads_from": 1}
reads.record(mv, "review", rrows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t8")
g("switch", "-q", "main"); commit("VERSION", "9.9.9\n", "release stamp"); g("update-ref", "refs/remotes/origin/main", "main"); g("switch", "-q", "loop/ver")
g("merge", "-q", "--no-edit", "origin/main")
check(open(os.path.join(tmp, "VERSION")).read() == "9.9.9\n", "(setup) main's VERSION commit merged cleanly into the branch")
commit("VERSION", "9.9.10\n", "Bump version to 9.9.10")
check(reads.review_gap(run, mv, "origin/main", "HEAD") is None, "main's own commit on VERSION (merged in) does not make the tool's honest bump look like a hand edit")
g("switch", "-q", "loop/x")
# the goal file: only the tool's own touches commit is bookkeeping; any other change to it stales a counted read
commit(".loop/goals/x.md", "# G\n\n- Touches: a\n\n## Verify by hand\n\n1. old\n\n## PR notes\n\n- old\n", "the goal file")
fresh = {"slug": "x", "reads_from": 1}
reads.record(fresh, "review", rrows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t3")
check(reads.review_gap(run, fresh, "origin/main", "HEAD") is None, "the goal file as read: no gap")
goal = os.path.join(tmp, ".loop/goals/x.md")
commit(".loop/goals/x.md", open(goal).read().replace("- old\n", "- new note\n"), "edit the PR notes")
check("(REVIEW_STALE)" in (reads.review_gap(run, fresh, "origin/main", "HEAD") or ""), "(a) an edit to the goal file's PR notes stales a counted read")
fresh = {"slug": "x", "reads_from": 1}
reads.record(fresh, "review", rrows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t4")
commit(".loop/goals/x.md", open(goal).read().replace("1. old", "1. changed step"), "edit verify by hand")
check("(REVIEW_STALE)" in (reads.review_gap(run, fresh, "origin/main", "HEAD") or ""), "(b) an edit to the goal file's Verify by hand stales a counted read")
fresh = {"slug": "x", "reads_from": 1}
reads.record(fresh, "review", rrows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t5")
commit(".loop/goals/x.md", open(goal).read().replace("- Touches: a", "- Touches: a, b"), "Goal: x touches")
check(reads.review_gap(run, fresh, "origin/main", "HEAD") is None, "(c) the tool's own touches commit does not stale a read")
commit(".loop/goals/x.md", open(goal).read().replace("- Touches: a, b", "- Touches: a, b, c").replace("1. changed step", "1. sneaked"), "Goal: x touches")
check("(REVIEW_STALE)" in (reads.review_gap(run, fresh, "origin/main", "HEAD") or ""), "a commit worded as the touches commit that changes more than the Touches line stales a read")
# the tool's own "pr: record issue states and the lane's results" commit: exempt by its exact subject and its files; a hand edit of the issues file is not
g("switch", "-q", "loop/ver")
pr1 = {"slug": "p1", "reads_from": 1}
reads.record(pr1, "review", "CHECK: review full 2\nREAD: %s full\n" % g("rev-parse", "HEAD"), "t10")
os.makedirs(os.path.join(tmp, ".loop"), exist_ok=True)
open(os.path.join(tmp, ".loop/regression-issues.tsv"), "w").write("issue\n"); open(os.path.join(tmp, ".loop/regression-runs.tsv"), "w").write("run\n"); g("add", ".loop/regression-issues.tsv", ".loop/regression-runs.tsv")
g("commit", "-qm", "pr: record issue states and the lane's results")
check(reads.review_gap(run, pr1, "origin/main", "HEAD") is None, "the tool's own pr record commit (issues and runs files) does not stale a read")
commit(".loop/regression-issues.tsv", "issue\nedited by hand\n", "hand edit of the issues file")
check("(REVIEW_STALE)" in (reads.review_gap(run, pr1, "origin/main", "HEAD") or ""), "a hand edit of the issues file stales a read")
# a plan read goes stale only when the plan file changed since it; the code changing does not
g("switch", "-q", "loop/x")
pl = {"slug": "pl", "reads_from": 1}
plan = ".loop/goals/pl.plan.md"
commit(plan, "plan v1\n", "the plan")
reads.record(pl, "plan", rows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t11")
commit(".loop/goals/pl.md", "# G\n\n- Touches: a\n\n## Done lines\n\n1. first\n\n## PR notes\n\n- n\n", "the goal file")
reads.record(pl, "plan", rows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t11b")
commit("src/after_plan.py", "code\n", "the build")
commit(".loop/goals/pl.md", open(os.path.join(tmp, ".loop/goals/pl.md")).read().replace("- n\n", "- note edited\n"), "edit the PR notes only")
check(reads.review_gap(run, pl, "origin/main", "HEAD") is None, "a plan read stays fresh when only code and the goal file's other sections changed after it")
commit(".loop/goals/pl.md", open(os.path.join(tmp, ".loop/goals/pl.md")).read().replace("1. first", "1. first, edited"), "edit a done line")
check("(REVIEW_STALE)" in (reads.review_gap(run, pl, "origin/main", "HEAD") or ""), "a plan read goes stale when a done line of the goal file changed since it")
reads.record(pl, "plan", rows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t11c")
commit(plan, "plan v2\n", "the plan changes")
check("(REVIEW_STALE)" in (reads.review_gap(run, pl, "origin/main", "HEAD") or ""), "a plan read goes stale when the plan file changed since it")
g("switch", "-q", "loop/x")
gone = {"slug": "gone", "reads_from": 1}
reads.record(gone, "review", rrows + "READ: %s full\n" % g("rev-parse", "HEAD"), "t9")
check("(REVIEW_STALE)" in (reads.review_gap(run, gone, "origin/does-not-exist", "HEAD") or ""), "a base that does not resolve stales the read (fail closed)")
check("checks" not in state and "read_checks" in state, "the recorded CHECK rows do not use the run record's own board field `checks`")
import ast  # the headless prompt carries the READ sentence too: it is in step_prompt, not only in the in-session block
src = open(os.path.join(root, "skills", "workflow-delivery", "scripts", "flow_steps.py")).read()
fn = {n.name: ast.get_source_segment(src, n) for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}
check("READ: <the 40 hex" in fn["step_prompt"] and "READ: <the 40 hex" not in src.replace(fn["step_prompt"], ""), "the READ sentence is in step_prompt (headless and in-session prompts), nowhere else")
dropped = {"slug": "dr", "reads_from": 1}
reads.record(dropped, "review", "CHECK: review full 2\nREAD: %s partial\n" % g("rev-parse", "HEAD"), "t12")
reads.record(dropped, "review", "CHECK: red-team full 2\nDEPTH: full\n", "t13")
check("review full 2" in dropped["read_checks"]["review"] and "(REVIEW_NOT_FULL)" in (reads.review_gap(run, dropped, "origin/main", "HEAD") or ""), "a later reply with other CHECK rows does not drop a recorded review check")
check(reads.bad_read(run, "CHECK: build-gate full 1\nREAD: skills/x.py, skills/y.py\nSTEP: done\n", "qa", None) == "" and reads.bad_read(run, "READ: skills/x.py\n", "build", 1) == "", "a qa or build reply with a stray READ line and no review CHECK row is accepted, as on main")
only = {"slug": "rt", "reads_from": 1}
reads.record(only, "qa", "CHECK: red-team full 2\nCHECK: build-gate full 1\nSTEP: done\n", "t14")
check("read_checks" not in only, "a reply with only red-team and build-gate CHECK rows leaves no read_checks")
# a goal started before this check (no reads_from) behaves exactly as on main: nothing is refused, recorded or staled
g("switch", "-q", "loop/x")
oldg = {"slug": "oldg"}
stray = "CHECK: review full 2\nREAD: all of it\nSTEP: done\n"
check(reads.bad_read(run, stray, "review", None) == "", "an old goal's reply with a review CHECK row and a stray READ line is accepted (as on main)")
reads.record(oldg, "review", stray + "READ: %s full\n" % g("rev-parse", "HEAD"), "t15")
check("read_checks" not in oldg and "reads" not in oldg, "nothing is recorded for an old goal")
commit("src/old_goal_change.py", "x\n", "code after")
check(reads.review_gap(run, dict(oldg, read_checks={"review": ["review full 2"]}, reads={"review": [{"head": head1, "full": True}]}), "origin/main", "HEAD") is None, "an old goal is never staled, even with recorded reads (main has no such gate)")
# the tool's own commits follow the config's version_file and wiki_dir
g("switch", "-q", "-c", "loop/cfg", "main")
cg = {"slug": "cg", "reads_from": 1}
reads.record(cg, "review", "CHECK: review full 2\nREAD: %s full\n" % g("rev-parse", "HEAD"), "t16")
os.makedirs(os.path.join(tmp, "wikidocs"), exist_ok=True)
os.makedirs(os.path.join(tmp, ".loop"), exist_ok=True)
commit("ver.txt", "2.0\n", "Bump version to 2.0")
open(os.path.join(tmp, "wikidocs/Page.md"), "w").write("p\n"); open(os.path.join(tmp, ".loop/regression-issues.tsv"), "w").write("i2\n"); g("add", "wikidocs/Page.md", ".loop/regression-issues.tsv")
g("commit", "-qm", "pr: record issue states and the lane's results")
cfg2 = {"version_file": "ver.txt", "wiki_dir": "wikidocs"}
check(reads.review_gap(run, cg, "origin/main", "HEAD", cfg2) is None, "with version_file and wiki_dir configured, the tool's own bump and pr-record commits do not stale a read")
check("(REVIEW_STALE)" in (reads.review_gap(run, cg, "origin/main", "HEAD") or ""), "without that config the same commits are the branch's own change (the defaults are VERSION and docs/wiki)")
# v120-how-we-build-1-2, done line 2: a READ mark states how many diff lines it read and the diff has (READ_COUNT_MISMATCH); on the old code each case prints FAIL
count_gap = getattr(reads, "count_gap", None)


def run_bytes(argv):
    done = subprocess.run(argv, cwd=tmp, capture_output=True, env=env)
    return done.returncode, done.stdout


def gap_of(text, head_now):
    return count_gap(run_bytes, text, "main", head_now) if count_gap else "(no count_gap in the code)"


g("switch", "-q", "main")
g("switch", "-q", "-c", "loop/count", "main")
commit("c.txt", "one\ntwo\nthree\n", "a new three-line file")
hc = g("rev-parse", "HEAD")  # the diff of a new three-line file has 9 lines: diff, new file mode, index, ---, +++, @@, three added
check(count_gap is not None and gap_of("READ: %s full\nREAD-COUNT: 9 of 9\nDEPTH: full\n" % hc, hc) == "", "a mark whose two numbers match the diff's real 9 lines is accepted: %r" % gap_of("READ: %s full\nREAD-COUNT: 9 of 9\n" % hc, hc))
check(count_gap is not None and "differ" in gap_of("READ: %s full\nREAD-COUNT: 120 of 400\n" % hc, hc), "READ-COUNT 120 of 400 (the two differ) is refused (READ_COUNT_MISMATCH)")
check(count_gap is not None and "has 9 lines" in gap_of("READ: %s full\nREAD-COUNT: 7 of 7\n" % hc, hc), "matching numbers that are not the diff's real count are refused")
check(count_gap is not None and "no `READ-COUNT" in gap_of("READ: %s full\n" % hc, hc), "a full mark with no READ-COUNT line is refused")
commit("c2.txt", "x\n", "a later commit")
hd = g("rev-parse", "HEAD")
check(count_gap is not None and "not the branch HEAD" in gap_of("READ: %s full\nREAD-COUNT: 9 of 9\n" % hc, hd), "an early head with no `for <short>` is refused: the mark must name the branch HEAD")
check(count_gap is not None and gap_of("READ: %s full for %s\nREAD-COUNT: 9 of 9\n" % (hc, hc[:7]), hd) == "", "an earlier commit's read, written `for <short>` with its own count, is accepted")
check(count_gap is not None and gap_of("READ: %s partial\n" % hd, hd) == "", "a partial mark is not this check's business")
open(os.path.join(tmp, "crlf.txt"), "wb").write(b"a\r\nb\r\n")
g("add", "crlf.txt"); g("commit", "-qm", "crlf")
he = g("rev-parse", "HEAD")
check(count_gap is not None and gap_of("READ: %s full\nREAD-COUNT: 9 of 9\n" % he, he) != "", "the count reads bytes: the diff of the whole branch now holds CRLF lines and more files, so the old 9 no longer matches")
print("%s: done lines 1 and 2: a CHECK row naming a review needs a current recorded read" % ("FAIL" if failed else "PASS"))
sys.exit(1 if failed else 0)
