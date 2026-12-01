#!/usr/bin/env python3
# windows: ok
"""The spec check: the 34 spec pages, their IDs, and the pointer pages that replaced the old pages (v110-spec-in-2).

check(root) returns findings `<CODE> <file>:<line>: <what>. Fix: <action>`; notes(root) returns NOTE lines.
Data is in spec_data.tsv beside this file (rows: floor, rename, page, id, old, oldpage, exempt, excluded). With no
docs/wiki/spec-*.md and no spec_data.tsv the check is silent, so docs.py can ship to other repos."""
import hashlib
import os
import re

DATA = "skills/workflow-docs/scripts/spec_data.tsv"
SECTIONS = ["Problem", "Where it runs", "Functional requirements", "Non-functional requirements", "Non-goals",
            "Success metrics", "Tests", "Settings", "Reference", "Revisions"]
SENT = ("This page moved. Its requirements now live in the spec pages linked below; the How-to-use guide still shows "
        "the old IDs, and this page lists where each one went.")
IDRE = r"[A-Z]{2,5}-\d+(?:\.\d+)?"
REQ = re.compile(r"^- \*\*(" + IDRE + r"(?:, " + IDRE + r")*)\*\*")


def load(root):
    d = {k: [] for k in ("floor", "page", "id", "old", "oldpage", "exempt", "excluded")}
    path = os.path.join(root, DATA)
    if not os.path.exists(path):
        return None
    for n, line in enumerate(open(path).read().split("\n"), 1):
        c = line.split("\t")
        if c[0] in d:
            d[c[0]].append((n, c))
    return d


def lines(root, name):
    try:
        return [x.rstrip("\r") for x in open(os.path.join(root, "docs", "wiki", name), newline="").read().split("\n")]
    except OSError:
        return None


def finding(code, f, n, what, fix):
    return "%s %s:%d: %s. Fix: %s" % (code, f, n, what, fix)


def pointer(root, name, d, ids, olds, pages):
    """Findings of one listed old page; the first is the one that matters, the rest are suppressed by the caller."""
    t = lines(root, name)
    f = "docs/wiki/" + name
    fix = "remove this line or move its requirement into the spec page; a pointer page holds only the allowed lines"
    if t is None:
        return [finding("SPEC_POINTER_SHAPE", f, 1, "the page is missing", "restore " + name)]
    if name.startswith("spec-"):
        return [finding("SPEC_POINTER_SHAPE", f, 1, "a spec page is listed as an old page", "remove it from the oldpage rows in " + DATA)]
    while t and t[-1] == "":
        t.pop()
    if not t or t[0] != "# " + name[:-3]:
        return [finding("SPEC_POINTER_SHAPE", f, 1, 'title must be "# %s"' % name[:-3], fix)]
    seen, cur, got = 0, None, {}
    for n, x in enumerate(t[1:], 2):
        if x == "" or x == SENT:
            continue
        m = re.match(r"^\[(spec-[A-Za-z]+\.md)\]\(\1\): .+$", x)
        if m:
            if m.group(1) not in pages or not os.path.exists(os.path.join(root, "docs", "wiki", m.group(1))):
                return [finding("SPEC_LINK_MISSING", f, n, m.group(1) + " does not exist", "use the spec page named in " + DATA)]
            continue
        m = re.match(r"^- (" + IDRE + r"): (?:moved to (" + IDRE + r")|Retired)$", x)
        if m and olds.get(m.group(1), (None, None))[1] == name:
            cur = m.group(1)
            got[cur] = [m.group(2)] if m.group(2) else ["retired"]
            if m.group(2):
                if m.group(2) not in ids:
                    return [finding("SPEC_ID_UNKNOWN", f, n, "%s is not a spec ID" % m.group(2), "see " + DATA)]
                seen += 1
            continue
        m = re.match(r"^  also: (" + IDRE + r"(?:, " + IDRE + r")*)$", x)
        if m:
            bad = [i for i in m.group(1).split(", ") if i not in ids]
            if bad:
                return [finding("SPEC_ID_UNKNOWN", f, n, "%s is not a spec ID" % bad[0], "see " + DATA)]
            got.setdefault(cur, []).extend(m.group(1).split(", "))
            continue
        return [finding("SPEC_POINTER_SHAPE", f, n, 'not a pointer line: "%s"' % x[:60], fix)]
    if not (seen or any("Retired" in x for x in t)):
        return [finding("SPEC_POINTER_SHAPE", f, 1, "names no new ID", fix)]
    for old, (new, page, row) in sorted(olds.items()):  # every old ID of this page moves to exactly the IDs its old row names
        if page == name and set(got.get(old, [])) != set(new.split(",")):
            return [finding("SPEC_OLD_UNRESOLVED", f, 1, "%s must be %s, the page says %s" % (old, "Retired" if new == "retired" else "moved to " + new, ", ".join(got.get(old, [])) or "nothing"), "fix the pointer line to the IDs " + DATA + " names")]
    return []


def check(root):
    d = load(root)
    wiki = os.path.join(root, "docs", "wiki")
    specs = sorted(x for x in os.listdir(wiki) if re.match(r"spec-[A-Za-z]+\.md$", x)) if os.path.isdir(wiki) else []
    if d is None:
        return []
    found = []
    pages = {c[1]: (int(c[2]), c[3], n) for n, c in d["page"]}
    ids = {c[1]: (c[2], n) for n, c in d["id"]}
    olds = {c[1]: (c[2], c[3], n) for n, c in d["old"]}
    for n, c in d["floor"]:
        have = {"pages": len(pages), "ids": len(ids), "principles": len({v[0] for v in pages.values()})}[c[1]]
        if have < int(c[2]):
            found.append(finding("SPEC_FLOOR", DATA, n, "%d %s, the floor is %s" % (have, c[1], c[2]), "restore the missing %s; the floor changes only on the owner's word" % c[1]))
    count = {}
    for name in specs:
        if name not in pages:
            found.append(finding("SPEC_PAGE_UNLISTED", "docs/wiki/" + name, 1, "a spec page not in " + DATA, "add its page row there"))
    where = {}
    for name, (pr, h, rown) in sorted(pages.items()):
        t = lines(root, name)
        f = "docs/wiki/" + name
        if t is None:
            found.append(finding("SPEC_PAGE_MISSING", DATA, rown, name + " does not exist", "restore it from the approved source"))
            continue
        raw = open(os.path.join(wiki, name), "rb").read()
        if hashlib.sha256(raw).hexdigest() != h:
            found.append(finding("SPEC_PAGE_HASH", f, 1, "the page differs from its recorded hash", "check the edit against the owner's record, then a pull request that names it changes the hash row"))
        heads = [x[4:] for x in t if x.startswith("### ")]
        if heads != SECTIONS:
            found.append(finding("SPEC_SECTION_ORDER", f, 1, "sections are %s, not the ten of FEAT-1 in order" % heads[:3], "put the ten ### sections in order: " + ", ".join(SECTIONS)))
        for n, x in enumerate(t, 1):
            m = REQ.match(x)
            if m:
                for i in m.group(1).split(", "):
                    if i in where:
                        found.append(finding("SPEC_ID_DUPLICATE", f, n, "%s is also at %s" % (i, where[i]), "keep it on one page"))
                    elif i not in ids:
                        found.append(finding("SPEC_ID_UNKNOWN", f, n, "%s is not in %s" % (i, DATA), "add an id row"))
                    where[i] = "%s:%d" % (f, n)
    for i, (pg, n) in sorted(ids.items()):
        if i not in where and pg in pages:
            found.append(finding("SPEC_ID_MISSING", DATA, n, "%s is on no spec page" % i, "restore its line on " + pg))
    per = {}
    for name, (pr, h, n) in pages.items():
        per.setdefault(pr, []).append(name)
    cap = 6
    for pr, v in sorted(per.items()):
        if len(v) > cap:
            found.append(finding("SPEC_PRINCIPLE_CAP", DATA, pages[v[0]][2], "principle %d has %d pages, at most %d" % (pr, len(v), cap), "move a page to another principle only on the owner's word"))
    exempt = {c[1] for n, c in d["exempt"]}
    listed = {c[1] for n, c in d["oldpage"]}
    for x in sorted(os.listdir(wiki)) if os.path.isdir(wiki) else []:
        if x.endswith(".md") and x not in listed and x not in pages and SENT in (lines(root, x) or []):
            found.append(finding("SPEC_POINTER_UNLISTED", "docs/wiki/" + x, 1, x + " is not listed in spec_data.tsv as an old page, so it is checked as a feature page", "list its old IDs in " + DATA + ", or give it the feature sections"))
    for n, c in d["oldpage"]:
        if c[1] in exempt:
            continue
        r = pointer(root, c[1], d, ids, olds, pages)
        found += r[:1]
        if not r and c[2] != "-" and lines(root, c[2]) is None:
            found.append(finding("SPEC_GUIDE_MISSING", "docs/wiki/" + c[1], 1, "the guide " + c[2] + " is gone", "restore it; guides are not edited in this goal"))
    return found


def notes(root):
    d = load(root)
    out = []
    for n, c in (d or {"exempt": []})["exempt"]:
        out.append(("NOTE OPEN: docs/wiki/%s: done line 3 open, %s" % (c[1], c[2])) if c[2].startswith("pending") else
                   ("NOTE: docs/wiki/%s: %s" % (c[1], c[2])))
    return out


def regression_links(root, rows):
    """rows: (file, line, link). Unknown or retired old IDs fail; moved old IDs, parents and new IDs pass."""
    d = load(root)
    if d is None:
        return []
    known = {c[1] for n, c in d["id"]}
    retired = {c[1] for n, c in d["old"] if c[2] == "retired"}
    moved = {c[1] for n, c in d["old"] if c[2] != "retired"}
    for o in list(moved):
        moved.add(o.split(".")[0])
    out = []
    for f, n, link in rows:
        if link in retired:
            out.append(finding("SPEC_LINK_RETIRED", f, n, "%s is a retired requirement" % link, "link a live requirement ID; see " + DATA))
        elif link not in known and link not in moved:
            out.append(finding("SPEC_LINK_UNKNOWN", f, n, "%s: no page has this ID" % link, "see " + DATA))
    return out


def pointers(root):
    """Stems of the listed old pages that are pointer pages now (docs.py leaves them out of the feature pages)."""
    d = load(root)
    if d is None:
        return set()
    pages = {c[1] for n, c in d["page"]}
    ids = {c[1] for n, c in d["id"]}
    olds = {c[1]: (c[2], c[3], n) for n, c in d["old"]}
    ex = {c[1] for n, c in d["exempt"]}
    return {c[1][:-3] for n, c in d["oldpage"] if c[1] not in ex and not pointer(root, c[1], d, ids, olds, pages)}


def seen(root):
    """Pre-fill for the regression-row LINK check: moved old IDs, their parents and the new IDs, each to its page."""
    d = load(root)
    out = {}
    ex = {c[1] for n, c in (d or {"exempt": []})["exempt"]}
    for n, c in (d or {"old": [], "id": []})["old"]:
        if c[2] != "retired" and c[3] not in ex:
            out[c[1]] = c[3][:-3]
            out.setdefault(c[1].split(".")[0], c[3][:-3])
    out.update({c[1]: c[2][:-3] for n, c in (d or {"id": []})["id"]})
    return out


def names(root):
    d = load(root)
    return {c[1][:-3] for n, c in (d or {"page": []})["page"]}


def line(root):
    d = load(root)
    if d is None:
        return ""
    return "SPEC %d pages, %d IDs, %d pointer pages: %s" % (len(d["page"]), len(d["id"]), len(pointers(root)), ", ".join(sorted(pointers(root))))


def quiet(root, found):
    """Two exemptions, said here: spec pages carry the approved text with its source links (DOC-19 LINKS does not apply
    to them), and a routine whose Runbook sits in the unchanged guide of a pointer page is not a routine on a missing page."""
    if load(root) is None:
        return found
    gone, held = names(root), pointers(root)
    try:
        rows = {l.split("\t")[0]: l.split("\t")[1].strip() for l in open(os.path.join(root, ".loop", "routines.tsv")) if "\t" in l and not l.startswith("#")}
    except OSError:
        rows = {}
    return [x for x in found if not (x[0] == "LINKS" and x[1] in gone) and not (
        x[0] == "FORMAT" and x[1].startswith("routines.tsv") and rows.get(re.sub(r".*got '([^']*)'.*", r"\1", x[2])) in held)]
