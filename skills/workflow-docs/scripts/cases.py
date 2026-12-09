#!/usr/bin/env python3
"""The owner's test cases on the spec pages (goal v140-test-cases-mine-5), part 1.

A case is one row of a spec page's Tests table: the requirement ID, then the
case's lines joined by <br> (a heading `**FEAT-2 case 1** (title)`, then
`Given: ...`, `When: ...`, `Then: ...`, `Checked by: ...`). The When value must
be a value in .loop/case-runs.tsv and the Checked by value one in
.loop/case-checkers.tsv, written exactly as in the file. Only the owner writes a
case or changes those two files; this script reads them and never writes.

  cases.py check [ROOT]   exit 0 when clean; exit 1 with one finding per line,
                          each naming the case ("FEAT-2 case 1") and the bad value
"""
import re
import sys
from pathlib import Path

LINES = ("Given", "When", "Then", "Checked by")
RUNS = ".loop/case-runs.tsv"
CHECKERS = ".loop/case-checkers.tsv"
HEADING = re.compile(r"^\*\*([A-Z][A-Z0-9]*-\d+) case (\d+)\*\*")
REQ_ID = re.compile(r"^[A-Z][A-Z0-9]*-\d+$")


def read_enum(root, rel):
    """The values of an enum file (first column, header line skipped), or None if absent."""
    path = Path(root) / rel
    if not path.is_file():
        return None
    rows = [ln.split("\t")[0].strip() for ln in path.read_text().splitlines() if ln.strip()]
    return rows[1:]


def cells_of(line):
    """The cells of a table row, outer pipes dropped."""
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read_cases(root):
    """Every case on the spec pages, as (page name, requirement ID, case number, {line name: value})."""
    found = []
    for page in sorted((Path(root) / "docs" / "wiki").glob("spec-*.md")):
        for line in page.read_text().splitlines():
            if not line.startswith("|"):
                continue
            cells = cells_of(line)
            if len(cells) < 2 or not REQ_ID.match(cells[0]):
                continue
            parts = [p.strip() for p in cells[1].split("<br>")]
            head = HEADING.match(parts[0])
            if not head:
                continue
            got = {}
            for part in parts[1:]:
                name, sep, value = part.partition(":")
                if sep and name.strip() in LINES:
                    got[name.strip()] = value.strip()
            found.append((page.name, head.group(1), int(head.group(2)), got))
    return found


def problems(root):
    """One finding per problem: a missing enum file, a missing line, a value not in its file."""
    runs, checkers = read_enum(root, RUNS), read_enum(root, CHECKERS)
    out = []
    for rel, vals in ((RUNS, runs), (CHECKERS, checkers)):
        if vals is None:
            out.append("%s: the file is missing" % rel)
    for page, req, num, got in read_cases(root):
        who = "%s case %d" % (req, num)
        for name in LINES:
            if not got.get(name):
                out.append("%s: no %s line (%s)" % (who, name, page))
        for name, vals, rel in (("When", runs, RUNS), ("Checked by", checkers, CHECKERS)):
            value = got.get(name)
            if value and vals is not None and value not in vals:
                out.append("%s: %s '%s' is not a value in %s (%s)" % (who, name, value, rel, page))
    return out


def cmd_check(root):
    found = problems(root)
    for item in found:
        print("FINDING cases: " + item)
    if not found:
        print("cases: ok, %d case(s)" % len(read_cases(root)))
    return 1 if found else 0


def main(argv):
    if argv and argv[0] in ("--help", "-h"):
        print(__doc__)
        return 0
    if not argv or argv[0] != "check":
        print(__doc__)
        return 2
    root = argv[1] if len(argv) > 1 else str(Path(__file__).resolve().parents[3])
    return cmd_check(root)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
