#!/usr/bin/env python3
"""The owner's test cases on the spec pages (goal v140-test-cases-mine-5), parts 1 and 2.

A case is one row of a spec page's Tests table: the requirement ID, then the
case's five parts in this order joined by <br> (a heading `**FEAT-2 case 1** (title)`,
then `Given: ...`, `When: ...`, `Then: ...`, `Checked by: ...`, `Blocking: ...`), then
the owner's `Checked on` cell. A case missing a part, or with them in another order,
is a finding. The When value must be a value in .loop/case-runs.tsv, the Checked by
value one in .loop/case-checkers.tsv and the Blocking value one in
.loop/case-blocking.tsv, written exactly as in the file. Only the owner writes a
case or changes those three files; this script reads them and never writes.

  cases.py check [ROOT]      exit 0 when clean; exit 1 with one finding per line,
                             each naming the case ("FEAT-2 case 1") and the bad value
  cases.py status [ROOT]     per requirement with no case "REQ: not checked"; per Reviewed
                             requirement none of whose cases counts "REQ: not enforced"; per case
                             its checker, and for a script case the command of its test
  cases.py notes [ROOT]      the NOTE lines of the requirements with no case; exit 0
  cases.py names [ROOT]      exit 1 naming a test with a proves mark and no case mark, or a
                             case mark that points at no case (a test with no mark is machinery)
  cases.py table [ROOT]      print the allowed-values table from the two value files
  cases.py rehash [ROOT]     write each spec page's sha256 into its row of spec_data.tsv,
                             changing no other byte; refuses if another line would change
  cases.py owner [ROOT]      the owner-checked cases and whether the owner has checked them
  cases.py rows [ROOT]       the ids of the regression rows; with LOOP_CASES_ONLY set, only
                             the rows whose description starts with the ID of a
                             `before merge` case, written [FEAT-2.c1]
  cases.py keep NEW OLD      exit 1 naming each case row deleted, changed or added
                             between the two roots
  cases.py guard BASE HEAD   keep's comparison between two git refs (read by git show)
"""
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)
LINES = ("Given", "When", "Then", "Checked by", "Blocking")
RUNS = ".loop/case-runs.tsv"
CHECKERS = ".loop/case-checkers.tsv"
BLOCKING = ".loop/case-blocking.tsv"
TESTS = "dev/toy/test_owner_cases.py"
RUNNER = "bash dev/toy/test-owner-cases.sh"
HEADING = re.compile(r"^\*\*([A-Z][A-Z0-9]*-\d+) case (\d+)\*\*")
REQ_ID = re.compile(r"^[A-Z][A-Z0-9]*-\d+$")
REQ_LINE = re.compile(r"^- \*\*([A-Z][A-Z0-9]*-\d+)\*\*")
TOPS, PAGES = {}, {}  # the checkout of a working folder; {case ID: Checked by} of a root (each read once)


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


def parse_page(text, page):
    """Every case row in a page's text, as dicts: page, req, num, got (the five parts), order (the part names as they appear), row, on (Checked on)."""
    found = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = cells_of(line)
        if len(cells) < 2 or not REQ_ID.match(cells[0]):
            continue
        parts = [p.strip() for p in cells[1].split("<br>")]
        head = HEADING.match(parts[0])
        if not head:
            continue
        got, order = {}, []
        for part in parts[1:]:
            name, sep, value = part.partition(":")
            if sep and name.strip() in LINES:
                got[name.strip()] = value.strip()
                order.append(name.strip())
        found.append({"page": page, "req": head.group(1), "num": int(head.group(2)), "got": got, "order": order,
                      "row": line.strip(), "on": cells[2] if len(cells) > 2 else ""})
    return found


def spec_pages(root):
    return sorted((Path(root) / "docs" / "wiki").glob("spec-*.md"))


def read_cases(root):
    """Every case on the spec pages of ROOT."""
    found = []
    for page in spec_pages(root):
        found += parse_page(page.read_text(), page.name)
    return found


def read_reqs(root):
    """Every requirement ID of the `- **ID** ...` lines on the spec pages, in order."""
    found = []
    for page in spec_pages(root):
        found += [m.group(1) for m in map(REQ_LINE.match, page.read_text().splitlines()) if m]
    return list(dict.fromkeys(found))


def case_id(case):
    return "%s.c%d" % (case["req"], case["num"])


def problems(root):
    """One finding per problem: a missing line, a value not in its file. With the case model off (a value file missing) nothing at all (C4841)."""
    if not on(root):
        return []
    runs, checkers, blocking = read_enum(root, RUNS), read_enum(root, CHECKERS), read_enum(root, BLOCKING)
    out = []
    for c in read_cases(root):
        who = "%s case %d" % (c["req"], c["num"])
        for name in LINES:
            if not c["got"].get(name):
                out.append("%s: no %s line (%s)" % (who, name, c["page"]))
        if c["order"] != [n for n in LINES if n in c["order"]]:
            out.append("%s: its parts are not in the order %s (%s)" % (who, ", ".join(LINES), c["page"]))
        for name, vals, rel in (("When", runs, RUNS), ("Checked by", checkers, CHECKERS), ("Blocking", blocking, BLOCKING)):
            value = c["got"].get(name)
            if value and vals is not None and value not in vals:
                out.append("%s: %s '%s' is not a value in %s (%s)" % (who, name, value, rel, c["page"]))
    path = Path(root) / ".loop" / "regression.tsv"
    for line in path.read_text().splitlines() if path.is_file() else []:
        cols = line.split("\t") + [""] * 8
        reason = why(cols, root) if line.strip() and line[0] != "#" and names(cols) else ""
        reason and out.append("row %s names %s: %s" % (cols[0], cols[5].strip().split("]")[0] + "]", reason))
    page = Path(root) / "docs" / "wiki" / "spec-FEAT.md"
    text = page.read_text() if page.is_file() else ""
    if runs is not None and checkers is not None and "**Run moments and who checks**" in text and table_text(root) not in text:
        out.append("the allowed-values table on spec-FEAT.md differs from `cases.py table`. Fix: paste its output")
    return out


def where(root=None):
    """ROOT, or with none the checkout of the working folder ('.' outside a git repo), found once per working folder."""
    if root is not None:
        return root
    here = os.getcwd()
    if here not in TOPS:
        TOPS[here] = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or "."
    return TOPS[here]


def on(root=None):
    """True where the case model is on: both value files exist (C4830). Else tests and rows count as before this goal; no root: the checkout of the working folder."""
    return all((Path(where(root)) / rel).is_file() for rel in (RUNS, CHECKERS))


def names(row):
    """True when a regression row (its columns) names an owner case: its description starts [FEAT-2.c1]."""
    return len(row) > 5 and bool(re.match(r"\[[A-Z][A-Z0-9]*-\d+\.c\d+\]", row[5].strip()))


def why(row, root=None):
    """'' when a regression row's case counts for it, else why not in plain words: the case is on a spec page, is a case of the row's own goal (row[3]) and is checked by a script (C4845, C4880)."""
    m = re.match(r"\[([A-Z][A-Z0-9]*-\d+)\.c(\d+)\]", row[5].strip()) if len(row) > 5 else None
    if not m:
        return "it names no case"
    key = os.path.realpath(str(where(root)))
    if key not in PAGES:
        PAGES[key] = {case_id(c): c["got"].get("Checked by", "") for c in read_cases(key)}
    by = PAGES[key].get("%s.c%d" % (m.group(1), int(m.group(2))))
    if by is None:
        return "no such case on any page"
    if m.group(1) != row[3]:
        return "it is a case of %s, and the row's goal is %s" % (m.group(1), row[3] or "none")
    return "" if by == "script" else "the owner checks it by hand" if by == "owner" else "no script checks it (Checked by: %s)" % by


def counts(row, root=None):
    """True when a regression row counts toward its requirement: it names a case that why() accepts."""
    return not why(row, root)


def unchecked(root):
    """The requirements with no case on any page."""
    have = {c["req"] for c in read_cases(root)}
    return [r for r in read_reqs(root) if r not in have]


def read_tests(root):
    """(test name, case IDs it carries out, IDs it proves) for each test_ function of the test file."""
    path = Path(root) / TESTS
    tests, marks = [], []
    if not path.is_file():
        return tests
    for line in path.read_text().splitlines():
        s = line.strip()
        if s.startswith("@"):
            marks.append(s)
        elif line.startswith("def "):
            m = re.match(r"def (test_\w+)\(", line)
            if m:
                joined = " ".join(marks)
                tests.append((m.group(1), re.findall(r'mark\.case\("([^"]+)"\)', joined),
                              re.findall(r'mark\.proves\("([^"]+)"\)', joined)))
            marks = []
        elif s and not s.startswith("#"):
            marks = []
    return tests


def names_findings(root):
    """A test with a proves mark and no case mark (TEST-2 case 1; a test with no mark is a machinery test, C4791), and a case mark that points at no case."""
    ids = {case_id(c) for c in read_cases(root)}
    out = []
    for name, cases, proves in read_tests(root):
        if proves and not cases:
            out.append("%s: a proves mark and no case mark, so it carries out no case of the owner's and is neither run nor counted" % name)
        out += ["%s: case mark %s points at no case on any page" % (name, c) for c in cases if c not in ids]
    return out


def reviewed(root):
    """The Reviewed requirement IDs of the spec pages, in page order: the lines `- **ID** (Reviewed) ...` and `- **ID** (Reviewed, Sensed) ...`, the pages' own status word.
    audit.py :79 still reads the old form (`- ID: **Reviewed DATE**` and a `Review: **Reviewed ` line), which is on no page: a finding, not fixed here."""
    found = []
    for page in spec_pages(root):
        found += [m.group(1) for m in (re.match(r"^- \*\*([A-Z][A-Z0-9]*-\d+)\*\* \(Reviewed[,)]", ln) for ln in page.read_text().splitlines()) if m]
    return list(dict.fromkeys(found))


def enforced(root, req):
    """True when one case of REQ counts: a script case named by a regression row that counts, or an owner case with a checked-on date."""
    if any(c["req"] == req and c["got"].get("Checked by") == "owner" and c["on"] for c in read_cases(root)):
        return True
    path = Path(root) / ".loop" / "regression.tsv"
    for line in path.read_text().splitlines() if path.is_file() else []:
        cols = line.split("\t") + [""] * 8
        m = re.match(r"\[([A-Z][A-Z0-9]*-\d+)\.c\d+\]", cols[5].strip()) if line.strip() and line[0] != "#" else None
        if m and m.group(1) == req and counts(cols, root):
            return True
    return False


def daily_states(root):
    """({row id: PASS or FAIL}, reader error): the covered rows in the latest daily run on main, read by sections._daily (C5015, C5016) for the table of ROOT.
    The error is the first line of what went wrong reading ("" when none); with no remote there is no reader and no error."""
    root = os.path.abspath(root)
    url = subprocess.run(["git", "-C", root, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    if not url:
        return {}, ""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sections
        return sections._daily("/".join(re.split(r"[:/]", url[:-4] if url.endswith(".git") else url)[-2:]), {}, root, strict=True), ""
    except Exception as err:
        return {}, (str(err).strip().splitlines() or [type(err).__name__])[0]


def daily_lines(root, c, states, error=""):
    """One line per covered regression row that names case C: the row's daily result, READER ERROR with the reader's error, or that there is no result."""
    try:
        with open(os.path.join(root, ".loop", "regression.tsv"), encoding="utf-8") as table:
            rows = [x.split("\t") + [""] * 6 for x in table if x[:1] != "#"]
    except OSError:
        return []
    return ["  daily on main: %s %s" % (r[0], "READER ERROR: " + error if error else states[r[0]] if r[0] in states else "no result (no daily run on main within 48 hours)")
            for r in rows if r[1] == "covered" and r[5].startswith("[%s]" % case_id(c))]


def status_lines(root):
    out = ["%s: not checked" % r for r in unchecked(root)]
    daily = None
    out += ["%s: not enforced" % r for r in reviewed(root) if not enforced(root, r)]
    carried = {}
    for name, cases, _ in read_tests(root):
        for c in cases:
            carried.setdefault(c, []).append(name)
    for c in read_cases(root):
        by = c["got"].get("Checked by", "")
        out.append("%s case %d: checked by %s, runs %s" % (c["req"], c["num"], by, c["got"].get("When", "")))
        if by == "script":
            tests = carried.get(case_id(c), [])
            out += ["  %s %s" % (RUNNER, t[len("test_"):]) for t in tests] or ["  no test carries it out yet"]
        elif by == "owner":
            out.append("  checked on %s" % c["on"] if c["on"] else "  waiting for the owner")
        if c["got"].get("When") == "daily on main":
            daily = daily_states(root) if daily is None else daily
            out += daily_lines(root, c, *daily)
    return out


def keep_findings(new, old):
    """One finding per case row deleted, changed or added from OLD to NEW (lists of parsed cases)."""
    a = {(c["req"], c["num"]): c["row"] for c in new}
    b = {(c["req"], c["num"]): c["row"] for c in old}
    out = []
    for key in sorted(set(a) | set(b)):
        who = "%s case %d" % key
        if key not in b:
            out.append("%s: added" % who)
        elif key not in a:
            out.append("%s: deleted" % who)
        elif a[key] != b[key]:
            out.append("%s: changed" % who)
    return out


def git(*args):
    p = subprocess.run(["git", *args], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit("cases: git %s failed: %s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def cases_at(ref):
    """The cases on the spec pages as they are at a git ref, read by git show."""
    found = []
    for path in git("ls-tree", "-r", "--name-only", ref, "docs/wiki").split("\n"):
        if re.match(r"^docs/wiki/spec-[^/]+\.md$", path):
            found += parse_page(git("show", "%s:%s" % (ref, path)), Path(path).name)
    return found


def report(found, ok):
    for item in found:
        print("FINDING cases: " + item)
    if not found:
        print(ok)
    return 1 if found else 0


def cmd_rows(root):
    only = os.environ.get("LOOP_CASES_ONLY")
    before = {case_id(c) for c in read_cases(root) if c["got"].get("When") == "before merge"}
    path = Path(root) / ".loop" / "regression.tsv"
    for line in path.read_text().splitlines() if path.is_file() else []:
        cols = line.split("\t")
        if not line.strip() or (only and len(cols) < 6):
            continue
        m = re.match(r"\[([A-Z][A-Z0-9]*-\d+\.c\d+)\]", cols[5].strip()) if only else None
        if only and not (m and m.group(1) in before):
            continue
        print(cols[0])
    return 0


def table_text(root):
    """The allowed-values table: Runs from case-runs.tsv, then Checked by from case-checkers.tsv, then Blocking from case-blocking.tsv, one row per value."""
    out = ["| Field | Value | Meaning |", "|---|---|---|"]
    for field, rel in (("Runs", RUNS), ("Checked by", CHECKERS), ("Blocking", BLOCKING)):
        path = Path(root) / rel
        rows = [ln.split("\t") + [""] for ln in path.read_text().splitlines() if ln.strip()] if path.is_file() else []
        out += ["| %s | %s | %s |" % (field, r[0].strip(), r[1].strip()) for r in rows[1:]]
    return "\n".join(out)


def cmd_rehash(root):
    """Write each spec page's sha256 into column 4 of its `page` row of spec_data.tsv; no other byte changes."""
    path = Path(root) / "skills" / "workflow-docs" / "scripts" / "spec_data.tsv"
    old = path.read_bytes().decode().splitlines(keepends=True)
    new = []
    for line in old:
        cols = line.rstrip("\n").split("\t")
        page = Path(root) / "docs" / "wiki" / cols[1] if cols[0] == "page" and len(cols) == 4 else None
        if page and not page.is_file():
            print("REFUSED: %s has no page file" % cols[1])
            return 1
        new.append(line if not page else "\t".join(cols[:3] + [hashlib.sha256(page.read_bytes()).hexdigest()]) + line[len(line.rstrip("\n")):])
    if [a for a, b in zip(old, new) if a != b and not a.startswith("page\t")] or len(old) != len(new):
        print("REFUSED: a line other than a page row would change")
        return 1
    path.write_bytes("".join(new).encode())
    print("rehash: %d page row(s) rewritten" % sum(a != b for a, b in zip(old, new)))
    return 0


def main(argv):
    if argv and argv[0] in ("--help", "-h"):
        print(__doc__)
        return 0
    cmd, args = (argv[0], argv[1:]) if argv else ("", [])
    root = args[0] if args else str(Path(__file__).resolve().parents[3])
    if cmd == "check":
        return report(problems(root), "cases: ok, %d case(s)" % len(read_cases(root)))
    if cmd == "status":
        print("\n".join(status_lines(root)))
        return 0
    if cmd == "notes":
        for r in unchecked(root):
            print("NOTE cases: %s is not checked (no owner case)" % r)
        return 0
    if cmd == "names":
        return report(names_findings(root), "cases: every test is marked and every case mark is real")
    if cmd == "owner":
        for c in read_cases(root):
            if c["got"].get("Checked by") == "owner":
                print("%s case %d: %s" % (c["req"], c["num"], "checked on " + c["on"] if c["on"] else "waiting for the owner"))
        return 0
    if cmd == "rows":
        return cmd_rows(root)
    if cmd == "table":
        print(table_text(root))
        return 0
    if cmd == "rehash":
        return cmd_rehash(root)
    if cmd in ("keep", "guard") and len(args) == 2:
        new, old = (read_cases(args[0]), read_cases(args[1])) if cmd == "keep" else (cases_at(args[1]), cases_at(args[0]))
        return report(keep_findings(new, old), "cases: no case row was added, changed or deleted")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
