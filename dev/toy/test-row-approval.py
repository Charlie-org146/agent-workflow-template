#!/usr/bin/env python3
# windows: ok
# reads: dev/toy/row_approval.py dev/toy/approved-row-changes.tsv .loop/regression.tsv dev/toy/hist.py dev/toy/test-skip-list.py
"""row-approval-names-change: an approved-row line excuses only the change it was written for. A line names its row, a record, a kind
and a hash of the row's text; an older line for another text, a moved row with no line, a removal with only a changed line, a hand-typed
`from -`, a three-column plain line and a duplicated id are each refused. Fixtures only; the one real-file check reads the committed
rows. usage: python3 dev/toy/test-row-approval.py (every PASS line is read by a row in .loop/regression.tsv)."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import hist  # noqa: E402
import row_approval as ra  # noqa: E402

failed, passed = [], []


def check(ok, what):
    print("%s: %s" % ("PASS" if ok else "FAIL", what), flush=True)
    (passed if ok else failed).append(what)


T1, T2, T3 = b"a\tland\ttrue\tone", b"a\tland\ttrue\ttwo", b"a\tland\ttrue\tthree"
B = b"b\tland\ttrue\tbee"
H1, H2, H3, HB = (ra.digest(x) for x in (T1, T2, T3, B))
MARK = ra.MARK


def lines(*rows):
    return "# header\n" + "\n".join(rows) + "\n"


def line(key, kind, h, frm, rec="TD1", what="why"):
    return "\t".join([key, rec, what, kind, h, frm])


def rows(*items):
    return ra.split_rows(b"\n".join(items) + b"\n")[0]


def stops(call):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            call()
    except SystemExit as e:
        return str(e.code)
    return ""


def run(diff, listed, main, work, twice=()):
    return ra.problems(diff, listed, rows(*main), rows(*work), twice)


EDIT = ["-" + T1.decode()]
# done line 1: a stale line is refused; a line matching hash and from passes
check(run(EDIT, lines(MARK, line("a", "changed", H1, H1)), [T1, B], [T2, B]) != [], "a stale line (right id, the old text's hash) refuses an edited row")
check(run(EDIT, lines(MARK, line("a", "changed", H2, H1)), [T1, B], [T2, B]) == [], "a line whose hash and from match the change excuses it")
check(run(EDIT, lines(MARK, line("a", "changed", H2, H1)), [T1, B], [T3, B]) != [], "a row edited again after its line was written is refused")
check(run(EDIT, lines(MARK, line("a", "changed", H2, HB)), [T1, B], [T2, B]) != [], "a line with a stale from (another base text) refuses the change")
check(run(EDIT, lines(MARK, line("a", "historic", "-", "-")), [T1, B], [T2, B]) != [], "a historic line excuses nothing")
check(run(EDIT, lines(MARK, line("a", "changed", H2, H1)), [T1, B], [T2, B], twice=["a"]) != [], "a duplicated row id fails the check outright")
# done line 2: a removal needs a line that names the removal
GONE = ["-" + T1.decode()]
check(run(GONE, lines(MARK, line("a", "changed", H1, H1)), [T1, B], [B]) != [], "a removed row with only a changed line is refused")
check(run(GONE, lines(MARK, line("a", "removed", H1, H1)), [T1, B], [B]) == [], "a removed row with a removed line and the right hash passes")
check(run(GONE, lines(MARK, line("a", "removed", H2, H1)), [T1, B], [B]) != [], "a removed line with another text's hash is refused")
# BR-NO-MOVE-EXCUSE: a byte-identical moved row needs a tool-written line, as today
check(run(EDIT, lines(MARK), [T1, B], [B, T1]) != [], "a moved, byte-identical row with no line FAILS")
check(run(EDIT, lines(MARK, line("a", "changed", H1, H1)), [T1, B], [B, T1]) == [], "a moved row with a line of its own text passes")
# the format
for what, bad in (("a malformed hash", line("a", "changed", "xyz", H1)), ("a missing kind", line("a", "", H2, H1)),
                  ("a three-column plain line", "a\tTD1\twhy"), ("a tab inside a field", line("a", "changed\tx", H2, H1))):
    check(run(EDIT, lines(MARK, bad, line("a", "changed", H2, H1)), [T1, B], [T2, B]) != [], "%s fails the format check" % what)
three = run(EDIT, lines(MARK, "a\tTD1\twhy"), [T1, B], [T2, B])
check(any("merge main (never rebase)" in x and "row_approval.py write" in x for x in three),
      "BR-INFLIGHT: an old three-column line is refused with 'merge main (never rebase)' and the write command")
# BR-FROM-DASH: `from -` only above the backfill marker
check(run(EDIT, lines(MARK, line("a", "changed", H2, "-")), [T1, B], [T2, B]) != [], "BR-FROM-DASH: a hand-typed from - below the marker is refused")
check(run(EDIT, lines(line("a", "changed", H2, "-"), MARK), [T1, B], [T2, B]) == [], "a backfilled from - above the marker still excuses today's exact text")
check(run(EDIT, lines(line("a", "changed", H3, "-"), MARK), [T1, B], [T2, B]) != [], "a backfilled from - line does not excuse a change to different text")
# the tool: no hand-typed hash, hashing from bytes
check(ra.digest(b"a\tx") != ra.digest(b"a\tx\r") != ra.digest(b"a\tx "), "BR-BYTES: a CR and a trailing space each change the hash")
check(ra.split_rows(b"a\tx\r\nb\ty\n")[0]["a"] == b"a\tx\r", "BR-BYTES: rows are split on newline only and keep a CR")
# backfill on a fixture: hashes main's file, later of two lines, historic for absent ids, prefixed lines byte for byte
old = ("# row id\trecord\twhat changed (x)\nx\tR1\told reason\nskip:z\tTD9\tskipped\nx\tR2\tnew reason\ny\tR3\tgone reason\nnone\tR4\tabsent reason\n")
main, work = rows(T1.replace(b"a\t", b"x\t"), b"y\tland\ttrue\tyy"), rows(T2.replace(b"a\t", b"x\t"))
new, done = ra.backfill(old, b"\n".join(main.values()) + b"\n", b"\n".join(work.values()) + b"\n")
got = [l.split("\t") for l in new.split("\n") if l and not l.startswith("#")]
mx = ra.digest(main["x"])
check(got[0][3:] == ["historic", "-", "-"] and got[2][3:] == ["changed", mx, "-"], "backfill hashes main's text, not the working tree, and the later of two lines takes the hash")
check(got[3][3] == "removed" and got[3][4] == ra.digest(main["y"]) and got[4][3] == "historic", "backfill marks a removed row and an id absent everywhere")
check(new.split("\n")[2] == "skip:z\tTD9\tskipped" and [g[1:3] for g in got if len(g) > 3] == [["R1", "old reason"], ["R2", "new reason"], ["R3", "gone reason"], ["R4", "absent reason"]]
      and MARK in new.split("\n"), "backfill keeps prefixed lines byte for byte, changes no record or reason, and writes the marker")
check("not on main" in stops(lambda: ra.backfill("q\tR\twhy\n", b"", b"q\tland\n")), "backfill stops and names a row this branch adds")
# write on a fixture repo
repo = tempfile.mkdtemp()
hist.fixture(repo, "init", "-q", "-b", "main", ".")
os.makedirs(os.path.join(repo, ".loop"))
open(os.path.join(repo, ".loop", "regression.tsv"), "wb").write(T1 + b"\n" + B + b"\n")
hist.fixture(repo, "add", "-A")
hist.fixture(repo, "commit", "-qm", "base")
hist.fixture(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
open(os.path.join(repo, ".loop", "regression.tsv"), "wb").write(T2 + b"\n")
ra.top, ra.LISTED = repo, os.path.join(repo, "approved.tsv")
open(ra.LISTED, "w").write("# header\n")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ra.cmd_write("a", "TD1", "edited", False)
    ra.cmd_write("b", "TD2", "removed", True)
printed = buf.getvalue().split("\n")
written = open(ra.LISTED).read()
check(printed[0] == line("a", "changed", H2, H1, "TD1", "edited") and printed[1] == line("b", "removed", HB, HB, "TD2", "removed")
      and written.split("\n")[1] == MARK and written.split("\n")[2:4] == printed[:2], "write prints the finished line, hash and from from the files, after the marker")
check(run(EDIT + ["-" + B.decode()], written, [T1, B], [T2]) == [], "the lines the tool wrote excuse exactly the change they were written for")
check(stops(lambda: ra.cmd_write("a", "TD1", "x", True)) != "" and stops(lambda: ra.cmd_write("nope", "TD1", "x")) != ""
      and stops(lambda: ra.cmd_write("a", "TD\t1", "x")) != "", "write refuses --removed for a row still there, an unknown id and a tab in an argument")
# the real file
hist.require(top, "the approved rows this test compares")
ra.top, ra.LISTED = top, os.path.join(here, "approved-row-changes.tsv")
base, main_data = ra.merge_base_text(top)
real_main, _ = ra.split_rows(main_data)
real_work, twice = ra.split_rows(open(os.path.join(top, ra.ROWS), "rb").read())
_, plain, mark, bad = ra.parse(open(ra.LISTED, encoding="utf-8").read())
check(not twice and not bad and not ra.line_problems(plain, mark), "the real approved lines are well formed and the real rows have no duplicated id")
newest = {}
for n, cols in plain:
    if cols[3] != "historic":
        newest[cols[0]] = cols
ok = all(c[4] == ra.digest(real_work[k]) if k in real_work else c[4] == ra.digest(real_main.get(k, b"")) for k, c in newest.items() if k in real_main or k in real_work)
check(ok and bool(newest), "no current row turns red: the newest line of each id carries the hash of today's row (%d ids)" % len(newest))
check(all(k in real_main for k, c in newest.items() if c[3] == "changed" and k in real_work and c[4] == ra.digest(real_work[k]) and c[5] != "-"), "a line with a real from names a row that is on main")
c858 = [c for _, c in plain if c[0] == "task-first-3" and c[1].startswith("C858")]
check(len(c858) == 1 and c858[0][3] == "changed" and c858[0][4] == ra.digest(real_work["task-first-3"]) and c858[0][5] != "-",
      "C858's task-first-3 line is on file, tool-written: its hash is the row's and its from is a real hash")
skip = subprocess.run([sys.executable, os.path.join(here, "test-skip-list.py")], capture_output=True, text=True, cwd=top)
check(skip.returncode == 0, "test-skip-list.py still passes with six-column plain lines beside the prefixed ones")
print("FAIL=%d PASS=%d" % (len(failed), len(passed)))
sys.exit(1 if failed else 0)
