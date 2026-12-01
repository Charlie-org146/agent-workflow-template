#!/usr/bin/env python3
"""Check docs/inventory/Rules-inventory.md against what is in the repo.

Usage: check-rules-inventory.py [PAGE]      check the page (exit 1 on any finding)
       check-rules-inventory.py --selftest  prove each check fires on a planted fault, then check the real page
"""
import re, sys, glob, os, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, "docs/inventory/Rules-inventory.md")
STATUS = {"standing", "retired", "removed", "folded"}
ROW = re.compile(r"^\| ((?:CH|CI|OP)-[A-Za-z0-9]+) \|(.*)\|\s*$")
BAD = [("path", re.compile("|".join(["/" + "Us" + "ers/", "~" + "/", "Docu" + "ments", "/ho" + "me/"]))),
       ("date", re.compile(r"\b20\d\d-\d\d-\d\d\b")),
       ("record number", re.compile(r"\b[Oo]\d{3,5}\b|\brecord \d+")),
       ("console record number", re.compile(r"\bC\d{3,5}\b")),
       ("worker name", re.compile(r"\bw-[a-z]+[a-z0-9-]*\d\b")),
       ("month-day date", re.compile(r"\b\d{2}-\d{2}\b")),
       ("session id", re.compile(r"local_[0-9a-f]{6}"))]


def spec_ids():
    ids = set()
    for f in glob.glob(os.path.join(ROOT, "docs/wiki/spec-*.md")):
        ids |= set(re.findall(r"^- \*\*([A-Z]+-\d+)\*\*", open(f).read(), re.M))
    return ids


def spec_pages():
    d = {}
    for f in glob.glob(os.path.join(ROOT, "docs/wiki/spec-*.md")):
        d[os.path.basename(f)[5:-3].upper()] = set(re.findall(r"^- \*\*([A-Z]+-\d+)\*\*", open(f).read(), re.M))
    return d


def check(text):
    out, seen, known, fam = [], set(), spec_ids(), spec_pages()
    reg = open(os.path.join(ROOT, ".loop/regression.tsv")).read()
    ids_tab = {}
    for n, line in enumerate(text.splitlines(), 1):
        for kind, rx in BAD:
            if rx.search(line):
                out.append("line %d: %s" % (n, kind))
        if re.match(r"^\| [A-Za-z]+-[A-Za-z0-9]+ \|", line) and not ROW.match(line) and not line.startswith(("| Id ", "| skipped-")):
            out.append("line %d: row id is not CH-, CI- or OP-" % n)
        m = ROW.match(line)
        if not m:
            continue
        rid, rest = m.group(1), m.group(2)
        fields = [c.strip() for c in rest.split(" | ")]
        if rid in seen:
            out.append("line %d: duplicate id %s" % (n, rid))
        seen.add(rid)
        if len(fields) != 4 or not all(fields):
            out.append("line %d: %s needs four non-empty fields after the id" % (n, rid))
            continue
        if not re.search(r"\((?:exact|partial)\)|^none\b|^temporary: retire", fields[1]):
            out.append("line %d: %s covering field has no grade, none or temporary: retire" % (n, rid))
        if re.search(r"\((?:exact|partial)\)", fields[1]) and not re.search(r"spec-[A-Z]+: [A-Z]+-\d+", fields[1]):
            out.append("line %d: %s has a grade but cites no id" % (n, rid))
        for pg in re.findall(r"spec-([A-Z]+)\b(?!:)", fields[1]):
            if pg not in fam:
                out.append("line %d: %s names spec page %s, which does not exist" % (n, rid, pg))
        if "\"" in line.split("|")[2]:
            out.append("line %d: %s summary holds a quote character" % (n, rid))
        if not re.match(r"(named check|mentioned only|unverified|none found)", fields[2]):
            out.append("line %d: %s enforcement is not one of the four kinds" % (n, rid))
        ids_tab.setdefault(rid[:2], []).append(rid)
        if not fields[3] in ("standing", "retired", "removed", "folded", "retired or folded", "removed or folded") and fields[3] not in STATUS:
            out.append("line %d: %s status looks wrong" % (n, rid))
        for fam_, sid in re.findall(r"spec-([A-Z]+): ([A-Z]+-\d+)", fields[1]):
            if sid not in fam.get(fam_, set()):
                out.append("line %d: %s cites %s on page %s, not there" % (n, rid, sid, fam_))
        names = []
        for grp in re.findall(r"\brows? ([a-z0-9-]+(?: and [a-z0-9-]+)*)", fields[2]):
            names += grp.split(" and ")
        for rw in names:
            if not re.search(r"^%s\t" % re.escape(rw), reg, re.M):
                out.append("line %d: %s names row %s, not in the regression table" % (n, rid, rw))
        for fp in re.findall(r"\b((?:skills|dev|\.github)/[A-Za-z0-9_./-]+\.(?:py|sh|yml))", fields[2]):
            if not os.path.exists(os.path.join(ROOT, fp)):
                out.append("line %d: %s names %s, not in the repo" % (n, rid, fp))
        for sid in re.findall(r"\b([A-Z]+-\d+)\b", fields[1]):
            if sid not in known and not sid.startswith(("CH-", "CI-", "OP-")):
                out.append("line %d: %s cites %s, not in the spec pages" % (n, rid, sid))
    for src, lst in ids_tab.items():
        m = re.search(r"^- %s: (.*)$" % src, text, re.M)
        if not m or [x.strip() for x in m.group(1).split(",")] != lst:
            out.append("id list for %s differs from its table" % src)
        c = re.search(r"\| %s[^|]*\| (\d+) \|" % {"CH": "Console", "CI": "Printed", "OP": "Operation"}[src], text)
        if not c or int(c.group(1)) != len(lst):
            out.append("count for %s differs from its table" % src)
    if not seen:
        out.append("no rows found")
    return out


def selftest():
    page = open(PAGE).read()
    if check(page):
        print("real page fails before planting:", check(page)[:3]); return 1
    row = next(l for l in page.splitlines() if l.startswith("| CH-S2 "))
    faults = {
        "bad id": page.replace(row, row.replace("|", "| ", 0) + "\n| CH-ZZ1 | x | spec-FAKE: FAKE-999 (exact) | none found | standing |", 1),
        "missing field": page.replace(row, "| CH-S2 | x | | none found | standing |", 1),
        "duplicate id": page.replace(row, row + "\n" + row, 1),
        "fifth field": page.replace(row, row.replace(" |", " | extra |", 1) if False else row[:-1] + "| extra |", 1),
        "empty field": page.replace(row, "| CH-S2 | x | spec-DOC: DOC-1 (exact) |  | standing |", 1),
        "id missing from list": page.replace(", CH-S2,", ",", 1),
        "wrong family": page.replace(row, row.replace("(partial)", "(partial) spec-GUARD: ACCS-1", 1) if "(partial)" in row else row + "\n| XX-1 | x | y | z | standing |", 1),
        "record number": page + "\n| CH-ZZ3 | x | y | z | see C998 |\n",
        "bad enforcement": page.replace(row, "| CH-S2 | x | spec-DOC: DOC-1 (exact) | bar | standing |", 1),
        "bad status": page.replace(row, row.rsplit("|", 2)[0] + "| bogus |", 1),
        "bare grade": page.replace(row, "| CH-S2 | x | (exact) | none found | standing |", 1),
        "second row name": page.replace("rows board-views-cards and board-views-lines", "rows board-views-cards and board-views-linez", 1),
        "date": page + "\n| CH-ZZ2 | x | y | z | on 2026-01-02 |\n",
        "path": page + "\nsee " + "/" + "Us" + "ers/x\n",
    }
    for name, bad in faults.items():
        if not check(bad):
            print("check did NOT fire on planted fault:", name); return 1
        print("fired on planted fault:", name)
    print("real page: clean")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    f = check(open(sys.argv[1] if len(sys.argv) > 1 else PAGE).read())
    print("\n".join(f) or "ok")
    sys.exit(1 if f else 0)
