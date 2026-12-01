#!/usr/bin/env python3
# windows: ok
# reads: dev/toy/hist.py dev/toy/approved-row-changes.tsv .loop/regression.tsv
"""Approved row changes (row-approval-names-change): a line in dev/toy/approved-row-changes.tsv excuses only the change it was written for.

A plain line has six tab-separated columns: row id, record, what changed, kind (changed, removed or historic), hash and from. `hash`
is the first 12 hex of the sha256 of the row's exact bytes (the whole line of .loop/regression.tsv, id and tabs included, no newline):
for `changed` the working row, for `removed` main's last text of it. `from` is the same hash of main's text at the merge base. A line
excuses a row only when its hash and from match; an older line for another text excuses nothing. `historic` lines excuse nothing.
Lines whose first column starts with skip:, setup:, known:, limit: or nightly: keep three columns and are read by other toys.
The lines above the backfill marker may carry `from -` (their old text was never recorded); every later line carries a real from.

usage: row_approval.py hash ID               print the hash of the working row
       row_approval.py write ID RECORD WHAT [--removed]   append the finished line (no hash is typed by hand) and print it
       row_approval.py backfill              write today's lines in the new format, hashing origin/main's file; prints every id
To fix a refused row after merging main: merge main (never rebase) and run the write command again."""
import hashlib
import os
import re
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import hist  # noqa: E402

LISTED = os.path.join(here, "approved-row-changes.tsv")
ROWS = ".loop/regression.tsv"
PREFIXES = ("skip:", "setup:", "known:", "limit:", "nightly:")
KINDS = ("changed", "removed", "historic")
MARK = "# backfilled above: lines above this one may carry from -; every line below carries a real from hash"
HEADER = ("# row id\trecord\twhat changed\tkind\thash\tfrom (v110-fast-text-2; TD1103; row-approval-names-change: a plain line has six "
          "columns, kind is changed, removed or historic, hash and from are 12 hex of the row's text; each line is an approved fold or re-key)")
HASH = re.compile(r"^[0-9a-f]{12}$")
FIX = "merge main (never rebase) and run: python3 dev/toy/row_approval.py write %s <record> <what changed>%s"


def digest(data):
    """First 12 hex of the sha256 of bytes, exactly as read."""
    return hashlib.sha256(data).hexdigest()[:12]


def split_rows(data):
    """({id: row bytes}, [ids seen twice]) of a regression.tsv read as bytes, split on newline only."""
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    rows, twice = {}, []
    for line in lines:
        if not line.strip():
            continue
        key = line.split(b"\t")[0].decode("utf-8", "replace")
        if key in rows:
            twice.append(key)
        rows[key] = line
    return rows, twice


def git_bytes(repo, what, *args):
    """git's output as bytes; a command that fails ends the test with a history code."""
    try:
        done = subprocess.run(["git", *hist.IDENTITY, *args], cwd=repo, capture_output=True)
    except OSError as error:
        hist.stop("HIST-E03", what, "git could not start: %s" % hist.screen(type(error).__name__))
    if done.returncode:
        hist.stop("HIST-E03", what, "git %s exited %d" % (args[0], done.returncode))
    return done.stdout


def parse(text):
    """(prefixed lines, plain lines [(position, columns)], marker position or None, format problems) of the approved-lines file."""
    prefixed, plain, mark, found = [], [], None, []
    for n, line in enumerate(text.split("\n")):
        if not line.strip():
            continue
        if line.startswith("#"):
            if line == MARK:
                mark = n
            continue
        cols = line.split("\t")
        if cols[0].startswith(PREFIXES):
            prefixed.append(cols)
            if len(cols) != 3 or not cols[1].strip() or not cols[2].strip():
                found.append("approved line %s: a prefixed line has three columns, a record and a reason" % cols[0])
        else:
            plain.append((n, cols))
    return prefixed, plain, mark, found


def line_problems(plain, mark):
    """The format problems of the plain lines: six columns, a known kind, 12-hex hash and from, a record and a reason."""
    found = []
    for n, cols in plain:
        if len(cols) != 6:
            found.append("approved line %s has %d columns, not six (id, record, what changed, kind, hash, from); %s" % (cols[0], len(cols), FIX % (cols[0], "")))
            continue
        key, record, what, kind, digest_, frm = cols
        if not record.strip() or not what.strip() or kind not in KINDS:
            found.append("approved line %s needs a record, a reason and a kind of changed, removed or historic" % key)
        elif kind == "historic":
            if digest_ != "-" or frm != "-":
                found.append("approved line %s: a historic line has - for hash and from" % key)
        elif not HASH.match(digest_) or not (HASH.match(frm) or (frm == "-" and mark is not None and n < mark)):
            found.append("approved line %s has a bad hash or from (from - is allowed only above the backfill marker)" % key)
    return found


def problems(diff_rows, listed, main_rows, work_rows, twice=()):
    """What stops the rows: duplicated ids, format problems, and every changed, moved or removed row (a `-` line of the diff against
    the merge base) with no line whose hash and from match its text. A move needs a line like any change (BR-NO-MOVE-EXCUSE)."""
    _, plain, mark, found = parse(listed)
    found = found + line_problems(plain, mark) + ["duplicated row id %s in the regression rows" % k for k in twice]
    for row in diff_rows:
        if not row.startswith("-") or row.startswith("---"):
            continue
        key = row[1:].split("\t")[0]
        old = main_rows.get(key, row[1:].encode("utf-8"))
        new = work_rows.get(key)
        kind, want = ("changed", digest(new)) if new is not None else ("removed", digest(old))
        have = digest(old)
        good = [c for n, c in plain if len(c) == 6 and c[0] == key and c[3] == kind and c[4] == want
                and (c[5] == have or (c[5] == "-" and mark is not None and n < mark))]
        if not good:
            found.append("row %s is %s with no matching line (want hash %s from %s); %s" % (
                key, kind, want, have, FIX % (key, " --removed" if kind == "removed" else "")))
    return found


def merge_base_text(repo=None):
    """(merge base, main's regression.tsv at it as bytes)."""
    repo = repo or top
    base = hist.run(repo, "the merge base", "merge-base", hist.REF, "HEAD").strip()
    return base, git_bytes(repo, "main's regression rows", "show", base + ":" + ROWS)


def no_tabs(*args):
    for arg in args:
        if "\t" in arg or "\n" in arg or "\r" in arg:
            sys.exit("REFUSED: a tab or a line break in an argument. Fix: write the words on one line without tabs.")


def cmd_hash(key):
    rows, _ = split_rows(open(os.path.join(top, ROWS), "rb").read())
    if key not in rows:
        sys.exit("REFUSED: no row %s in the working rows. Fix: check the id." % key)
    print(digest(rows[key]))


def cmd_write(key, record, what, removed=False):
    no_tabs(key, record, what)
    if not record.strip() or not what.strip():
        sys.exit("REFUSED: a record and a reason are needed. Fix: name the record and what changed.")
    main_rows, _ = split_rows(merge_base_text()[1])
    work_rows, _ = split_rows(open(os.path.join(top, ROWS), "rb").read())
    if key not in main_rows:
        sys.exit("REFUSED: row %s is not on main, so no line is needed for it (a row a branch adds needs none). Fix: check the id." % key)
    have = digest(main_rows[key])
    if removed:
        if key in work_rows:
            sys.exit("REFUSED: row %s is still in the working rows. Fix: run without --removed." % key)
        kind, mine = "removed", have
    else:
        if key not in work_rows:
            sys.exit("REFUSED: row %s is not in the working rows. Fix: run with --removed." % key)
        kind, mine = "changed", digest(work_rows[key])
    line = "\t".join([key, record, what, kind, mine, have])
    text = open(LISTED, encoding="utf-8").read()
    if MARK not in text.split("\n"):
        text = text.rstrip("\n") + "\n" + MARK + "\n"
    with open(LISTED, "w", encoding="utf-8") as f:
        f.write(text.rstrip("\n") + "\n" + line + "\n")
    print(line)


def backfill(text, main_data, work_data):
    """(new text, {kind: [ids]}) with every plain three-column line rewritten in the new format from main's file; the later line of a
    duplicated id takes the hash and the earlier becomes historic; prefixed lines and comments stay byte for byte."""
    main_rows, _ = split_rows(main_data)
    work_rows, _ = split_rows(work_data)
    lines = text.split("\n")
    last = {}
    for n, line in enumerate(lines):
        cols = line.split("\t")
        if line.strip() and not line.startswith("#") and not cols[0].startswith(PREFIXES) and len(cols) == 3:
            last[cols[0]] = n
    done = {"changed": [], "removed": [], "historic": []}
    for n, line in enumerate(lines):
        cols = line.split("\t")
        if n == 0 and line.startswith("# row id\trecord\twhat changed") and "\tkind\t" not in line:
            lines[n] = HEADER
        if not line.strip() or line.startswith("#") or cols[0].startswith(PREFIXES) or len(cols) != 3:
            continue
        key = cols[0]
        if key in work_rows and key not in main_rows:
            raise SystemExit("STOP: row %s is on this branch but not on main. Fix: say how its line should read." % key)
        if n != last[key] or (key not in main_rows):
            kind, h = "historic", "-"
        elif key in work_rows:
            kind, h = "changed", digest(main_rows[key])
        else:
            kind, h = "removed", digest(main_rows[key])
        done[kind].append(key)
        lines[n] = "\t".join(cols + [kind, h, "-"])
    out = "\n".join(lines).rstrip("\n") + "\n"
    if MARK not in out.split("\n"):
        out += MARK + "\n"
    return out, done


def cmd_backfill():
    text = open(LISTED, encoding="utf-8").read()
    new, done = backfill(text, git_bytes(top, "main's regression rows", "show", hist.REF + ":" + ROWS), open(os.path.join(top, ROWS), "rb").read())
    with open(LISTED, "w", encoding="utf-8") as f:
        f.write(new)
    for kind, ids in done.items():
        print("%s (%d): %s" % (kind, len(ids), " ".join(ids)))


def main(argv):
    if len(argv) >= 3 and argv[1] == "hash":
        cmd_hash(argv[2])
    elif len(argv) >= 5 and argv[1] == "write" and (len(argv) == 5 or (len(argv) == 6 and argv[5] == "--removed")):
        cmd_write(argv[2], argv[3], argv[4], len(argv) == 6)
    elif len(argv) == 2 and argv[1] == "backfill":
        cmd_backfill()
    else:
        sys.exit(__doc__.split("usage:")[1].strip().split("\n\n")[0].replace("\n       ", "\nusage: "))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
