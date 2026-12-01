#!/usr/bin/env python3
"""Check docs/inventory/Rules-inventory.md against what is in the repo.

Usage: check-rules-inventory.py [PAGE]      check the page (exit 1 on any finding)
       check-rules-inventory.py --selftest  prove each check fires on a planted fault, then check the real page
"""
import re, sys, glob, os, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, "docs/inventory/Rules-inventory.md")
ROW = re.compile(r"^\| ((?:CH|CI|OP)-[A-Za-z0-9]+) \|(.*)\|\s*$")
BAD = [("path", re.compile("|".join(["/" + "Us" + "ers/", "~" + "/", "Docu" + "ments", "/ho" + "me/"]))),
       ("date", re.compile(r"\b20\d\d-\d\d-\d\d\b")),
       ("record number", re.compile(r"\b[Oo]\d{3,5}\b|\brecord \d+")),
       ("session id", re.compile(r"local_[0-9a-f]{6}"))]


def spec_ids():
    ids = set()
    for f in glob.glob(os.path.join(ROOT, "docs/wiki/spec-*.md")):
        ids |= set(re.findall(r"^- \*\*([A-Z]+-\d+)\*\*", open(f).read(), re.M))
    return ids


def check(text):
    out, seen, known = [], set(), spec_ids()
    for n, line in enumerate(text.splitlines(), 1):
        for kind, rx in BAD:
            if rx.search(line):
                out.append("line %d: %s" % (n, kind))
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
        for sid in re.findall(r"\b([A-Z]+-\d+)\b", fields[1]):
            if sid not in known and not sid.startswith(("CH-", "CI-", "OP-")):
                out.append("line %d: %s cites %s, not in the spec pages" % (n, rid, sid))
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
