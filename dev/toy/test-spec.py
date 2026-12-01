#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-docs/scripts/spec.py skills/workflow-docs/scripts/spec_data.tsv docs/wiki
"""The spec is in (v110-spec-in-2, done lines 1 to 4): the 34 spec pages, the pointer pages and the fail-closed rule.

Red first: spec.py does not exist yet. Fixture repos are built in a temp dir, so every case runs in a clean root.
Interface under test: spec.check(root) returns a list of finding lines `<CODE> <file>:<line>: <what>. Fix: <action>`.
spec_data.tsv rows (tab separated): floor <name> <n> | page <file> <principle> <sha256> | id <NEW> <file> |
old <OLD> <NEW,NEW | retired> <file> | oldpage <file> <guide> | rename <OLD> <NEW>.
SPEC_SRC_GUIDED and SPEC_SRC_ASPECT (never committed) point at the two approved source files; without them the
per-page sha256 column is the proof, and the toy FAILS when both are absent. SPEC=PATH tests another copy of spec.py."""
import hashlib
import importlib.util
import os
import re
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, "..", ".."))
failed = []
passed = []


def check(ok, text):
    print(("PASS: " if ok else "FAIL: ") + text)
    if ok:
        passed.append(text)
    if not ok:
        failed.append(text)


path = os.environ.get("SPEC") or os.path.join(root, "skills", "workflow-docs", "scripts", "spec.py")
if not os.path.exists(path):
    check(False, "spec.py exists at %s" % os.path.relpath(path, root))
    print("FAIL=%d" % len(failed))
    sys.exit(1)
mod = importlib.util.spec_from_file_location("spec", path)
spec = importlib.util.module_from_spec(mod)
mod.loader.exec_module(spec)

SECTIONS = ["Problem", "Where it runs", "Functional requirements", "Non-functional requirements", "Non-goals",
            "Success metrics", "Tests", "Settings", "Reference", "Revisions"]
SENTENCE = spec.SENT


def page_text(title, principle, ids, order=None):
    out = ["# %s" % title, "Principle: %d x" % principle, ""]
    for s in order or SECTIONS:
        out += ["### %s" % s, ""]
        if s == "Functional requirements":
            out += ["- **%s** (New) text of %s" % (i, i) for i in ids] + [""]
    return "\n".join(out) + "\n"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def pointer(name, spec_name, moves, extra=()):
    lines = ["# %s" % name, "", SENTENCE, "", "[%s](%s): %s" % (spec_name, spec_name, name), ""]
    lines += ["- %s: %s" % (o, n) for o, n in moves] + list(extra)
    return "\n".join(lines) + "\n"


def build(pages=1, old=None, floor=None, mutate=None):
    """A fixture root with `pages` spec pages (MACH-n ids) and one old page `Machines.md` (a pointer)."""
    d = tempfile.mkdtemp()
    wiki = os.path.join(d, "docs", "wiki")
    os.makedirs(wiki)
    data = []
    texts = {}
    for p in range(pages):
        pre = "MACH" if p == 0 else "OT" + chr(64 + p)
        ids = ["%s-1" % pre, "%s-2" % pre]
        name = "spec-%s.md" % pre
        texts[name] = page_text("Page %d" % p, 1 + p % 9, ids)
        data.append("page\t%s\t%d\t%s" % (name, 1 + p % 9, sha(texts[name])))
        data += ["id\t%s\t%s" % (i, name) for i in ids]
    data.append("old\tMCH-1\tMACH-1\tMachines.md")
    data.append("old\tMCH-2\tretired\tMachines.md")
    data.append("old\tMCH-3.1\tMACH-2\tMachines.md")
    data.append("oldpage\tMachines.md\tHow-to-use-Machines.md")
    data.append("floor\tpages\t%d" % (pages if floor is None else floor))
    data.append("floor\tids\t%d" % (pages * 2))
    data.append("floor\tprinciples\t%d" % min(pages, 9))
    texts["Machines.md"] = pointer("Machines", "spec-MACH.md", [("MCH-1", "moved to MACH-1"), ("MCH-2", "Retired"), ("MCH-3.1", "moved to MACH-2")])
    if mutate:
        mutate(texts, data)
    for n, t in texts.items():
        with open(os.path.join(wiki, n), "w", newline="") as f:
            f.write(t)
    os.makedirs(os.path.join(d, "skills", "workflow-docs", "scripts"))
    with open(os.path.join(d, "skills", "workflow-docs", "scripts", "spec_data.tsv"), "w") as f:
        f.write("\n".join(data) + "\n")
    with open(os.path.join(wiki, "How-to-use-Machines.md"), "w") as f:
        f.write("# How to use Machines\n")
    return d


def run(d):
    try:
        return spec.check(d)
    except SystemExit:
        return ["EXIT"]


def codes(found):
    return [f.split(" ", 1)[0] for f in found]


def shaped(found):
    return all(re.match(r"^[A-Z_]+ \S+:\d+: .+\. Fix: .+", f) for f in found)


# the clean fixture passes
f = run(build(pages=2, floor=2))
check(f == [], "a clean fixture of 2 spec pages and 1 pointer page has no finding: %s" % f[:2])

# done line 1: counts and every ID once
f = run(build(pages=2, floor=3))
check("SPEC_FLOOR" in codes(f) and shaped(f), "a page count under the floor is a SPEC_FLOOR finding with file:line and Fix")


def dup_id(texts, data):
    texts["spec-OTA.md"] = texts["spec-OTA.md"].replace("OTA-2", "MACH-1")


f = run(build(pages=2, floor=2, mutate=dup_id))
check("SPEC_ID_DUPLICATE" in codes(f) and any("spec-MACH.md" in x and "spec-OTA.md" in x for x in f),
      "an ID on two pages names both places")

# build note 20: the source form `- **ID** (Status) text` is found once; an ID written twice on one page is caught
def twice(texts, data):
    texts["spec-OTA.md"] = texts["spec-OTA.md"].replace("- **OTA-2** (New) text of OTA-2", "- **OTA-2** (New) text of OTA-2\n- **OTA-2** (New) again")


f = run(build(pages=2, floor=2, mutate=twice))
check("SPEC_ID_DUPLICATE" in codes(f), "an ID written twice on one page is a SPEC_ID_DUPLICATE finding")
check(run(build(pages=2, floor=2)) == [], "a spec page in the source form `- **ID** (New) text` finds each ID once")

# done line 2: FEAT-1 sections in order, one principle per page, at most 5 per principle
swap = SECTIONS[:]
swap[0], swap[1] = swap[1], swap[0]


def bad_order(texts, data):
    texts["spec-OTA.md"] = page_text("Page 1", 2, ["OTA-1", "OTA-2"], swap)


f = run(build(pages=2, floor=2, mutate=bad_order))
check("SPEC_SECTION_ORDER" in codes(f), "sections out of order are a SPEC_SECTION_ORDER finding")


def spread(over):
    """Every fixture page's principle by name: `over` pages (MACH, OTA, ...) under principle 5, the rest one under each other principle."""
    others = [1, 2, 3, 4, 6, 7, 8, 9]

    def mutate(texts, data):
        names = ["spec-MACH.md"] + ["spec-OT%s.md" % chr(64 + p) for p in range(1, over + len(others))]
        for k, name in enumerate(names):
            pr = 5 if k < over else others[k - over]
            data[:] = [re.sub(r"^(page\t%s\t)\d+" % re.escape(name), r"\g<1>%d" % pr, x) for x in data]
    return mutate


# 6 pages under one principle meet every floor and pass clean; a 7th is refused by name, with the cap's number in the text
f = run(build(pages=14, floor=14, mutate=spread(6)))
check(f == [], "a 6th page under one principle passes the cap: %s" % f[:3])
f = run(build(pages=15, floor=15, mutate=spread(7)))
check(any(x.startswith("SPEC_PRINCIPLE_CAP") and "at most 6" in x for x in f), "a 7th page under one principle is a SPEC_PRINCIPLE_CAP finding: %s" % f[:3])

# done line 3: pointer pages, fail closed
check(run(build(pages=2, floor=2)) == [], "a listed page with only pointer lines passes")


def req_line(texts, data):
    texts["Machines.md"] += "- MCH-9: **Unreviewed** a requirement\n"


f = run(build(pages=2, floor=2, mutate=req_line))
check(codes(f)[:1] == ["SPEC_POINTER_SHAPE"] and shaped(f), "(b) a listed page with a requirement line: SPEC_POINTER_SHAPE comes first")
check(not any(c in ("SECTIONS", "HOWTO", "LINK", "IDS") for c in codes(f)), "(b) the cascade for that page is suppressed")
check(all("run" not in x.split("Fix:")[-1].lower() or "regenerate" not in x.lower() for x in f), "(b) no Fix says to regenerate")


def unlisted(texts, data):
    data[:] = [x for x in data if not x.startswith("oldpage\tMachines.md")]


f = run(build(pages=2, floor=2, mutate=unlisted))
check(any("not listed in spec_data.tsv" in x for x in f), "(a) an unlisted pointer-shaped page is checked as a feature page")


def prose_also(texts, data):
    texts["Machines.md"] += "  also: the machines now run faster than before\n"


f = run(build(pages=2, floor=2, mutate=prose_also))
check("SPEC_POINTER_SHAPE" in codes(f), "(g) requirement text on an also: line fails")


def target_unknown(texts, data):
    texts["Machines.md"] = texts["Machines.md"].replace("moved to MACH-1", "moved to ZZZZ-9")


f = run(build(pages=2, floor=2, mutate=target_unknown))
check(codes(f)[:1] == ["SPEC_ID_UNKNOWN"], "(n) a moved-to target that is no spec ID: SPEC_ID_UNKNOWN first")


def link_missing(texts, data):
    texts["Machines.md"] = texts["Machines.md"].replace("spec-MACH.md", "spec-NOPE.md")


f = run(build(pages=2, floor=2, mutate=link_missing))
check("SPEC_LINK_MISSING" in codes(f), "(o) a link line to a spec page that does not exist fails")


def empty_target(texts, data):
    texts["Machines.md"] = texts["Machines.md"].replace("moved to MACH-1", "moved to")


check("SPEC_POINTER_SHAPE" in codes(run(build(pages=2, floor=2, mutate=empty_target))), "(j) an empty moved-to target fails")


def old_target(texts, data):
    texts["Machines.md"] = texts["Machines.md"].replace("moved to MACH-1", "moved to MCH-2")


check(codes(run(build(pages=2, floor=2, mutate=old_target))) == ["SPEC_ID_UNKNOWN"],
      "(k) a pointer whose target is an old ID fails")


def crlf(texts, data):
    texts["Machines.md"] = texts["Machines.md"].replace("\n", "\r\n")


check(run(build(pages=2, floor=2, mutate=crlf)) == [],
      "(h) CRLF has one stated outcome: a CRLF pointer page is accepted with no finding, never a crash")


def guide_gone(texts, data):
    pass


d = build(pages=2, floor=2)
os.remove(os.path.join(d, "docs", "wiki", "How-to-use-Machines.md"))
check("SPEC_GUIDE_MISSING" in codes(run(d)), "(t) a pointer page whose guide file is gone: SPEC_GUIDE_MISSING")


def spec_as_old(texts, data):
    data.append("oldpage\tspec-OTA.md\tHow-to-use-Machines.md")


check(codes(run(build(pages=2, floor=2, mutate=spec_as_old))) == ["SPEC_POINTER_SHAPE"],
      "(f) a spec page listed as an old page fails")

# done line 4: regression-row links (spec.link_finding(root, rows) takes (file, line, link) rows)
rows = lambda *links: [(".loop/regression.tsv", i + 1, k) for i, k in enumerate(links)]
d = build(pages=2, floor=2)
check(spec.regression_links(d, rows("MCH-1", "MACH-1", "MCH-3")) == [],
      "(m) a row linking a moved old ID, a new ID and a parent ID passes")
check("SPEC_LINK_RETIRED" in codes(spec.regression_links(d, rows("MCH-2"))), "(l) a row linking a retired ID fails")
check(codes(spec.regression_links(d, rows("ZZZZ-1"))) == ["SPEC_LINK_UNKNOWN"],
      "done line 4: a toy row with an unknown ID fails")


# the two check loosenings, scoped (TD2434; PR notes name them): spec.quiet drops only DOC-19 LINKS on spec pages and
# only the routines.tsv FORMAT finding of a routine whose page is a pointer page
d = build(pages=2, floor=2)
os.makedirs(os.path.join(d, ".loop"), exist_ok=True)
open(os.path.join(d, ".loop", "routines.tsv"), "w").write("# routine\tpage\nround-a\tMachines\nround-b\tOtherPage\n")
links = ("LINKS", "spec-MACH", "DOC-19 line 5 holds 'https://x.example/', outside this repo. Fix: say it in words")
gone = [
    links,
    ("LINKS", "Documentation", "DOC-19 line 5 holds 'https://x.example/', outside this repo. Fix: say it in words"),
    ("SECTIONS", "spec-MACH", "DOC-25 missing sections"),
    ("FORMAT", "routines.tsv:2", "Runbook: DOC-16 a routine on a feature page (got 'round-a'). Fix: x"),
    ("FORMAT", "routines.tsv:3", "Runbook: DOC-16 a routine on a feature page (got 'round-b'). Fix: x"),
    ("FORMAT", "Home:1", "Runbook: DOC-16 a routine on a feature page (got 'round-a'). Fix: x"),
]
kept = spec.quiet(d, gone)
check(links not in kept, "loosening 1: a DOC-19 LINKS finding on a spec page is dropped")
check(gone[1] in kept, "loosening 1 scope: a LINKS finding on any other page is kept")
check(gone[2] in kept, "loosening 1 scope: any other finding on a spec page is kept")
check(gone[3] not in kept, "loosening 2: the routines.tsv FORMAT finding of a routine on a pointer page is dropped")
check(gone[4] in kept and gone[5] in kept, "loosening 2 scope: a routine on another page, and a FORMAT finding elsewhere, are kept")
check(spec.quiet(tempfile.mkdtemp(), gone) == gone, "no spec data in the repo: nothing is dropped")


# loosening 3 (TD2434 A): Home's DOC-23 "a How-to link per feature" accepts a #### heading whose own block links a spec page
sys.path.insert(0, os.path.join(root, "skills", "workflow-docs", "scripts"))
import shutil
import render  # noqa: E402


def home_findings(change):
    t = tempfile.mkdtemp()
    shutil.copytree(os.path.join(root, "docs", "wiki"), os.path.join(t, "docs", "wiki"))
    shutil.copy(os.path.join(root, "README.md"), t)
    for rel in (".loop/config.json", ".loop/docs.tsv", "skills/workflow-health/references/commands.md"):
        os.makedirs(os.path.dirname(os.path.join(t, rel)), exist_ok=True)
        shutil.copy(os.path.join(root, rel), os.path.join(t, rel))
    home = os.path.join(t, "docs", "wiki", "Home.md")
    text = change(open(home).read())
    open(home, "w").write(text)
    return [x for x in render.front(t, []) if x[1].startswith("Home")]


got = home_findings(lambda h: h)
check(got == [], "loosening 3: Home with spec-page headings that link their spec page passes: %s" % got[:1])
bogus = lambda h: h.replace("#### Goals\n", "#### Goals\n\n#### Nothing here\n\nno link at all\n", 1)
check(len(home_findings(bogus)) == 1, "loosening 3 scope: a #### heading with neither a How-to link nor a spec-page link still fails")


# build note 26: sections.what (the README's What this is, written from Delivery's DEL-19) leaves the text alone when
# Delivery is a pointer page, so a render writes no garbage into the README
import sections  # noqa: E402
pointer_delivery = "# Delivery\n\n" + spec.SENT + "\n\n- DEL-19: moved to GOAL-1\n  also: GOAL-2\n"
check(not sections.what(pointer_delivery), "sections.what returns nothing for a pointer Delivery page (no garbage in What this is)")
check(bool(sections.what("- DEL-19: **Unreviewed** text\n  - a bullet\n")), "sections.what still writes the block from a real DEL-19 with bullets")

# build note 28 (console C21, TD2484): START.md's Features table keeps a row for each old feature whose page is a pointer page,
# read from its How-to-use guide (milestone, what it's for) and its docs.tsv skills' commands; main's table had one row each
import entry  # noqa: E402
feat = build()
with open(os.path.join(feat, "docs", "wiki", "How-to-use-Machines.md"), "w") as f:
    f.write("# How to use Machines\n\n## What it's for\n\nA second machine reaches the same working loop. It sets up the same way.\n\n## Milestone\n\n- Milestone: [Machines](https://example.test/milestone/23)\n")
os.makedirs(os.path.join(feat, ".loop"))
with open(os.path.join(feat, ".loop", "docs.tsv"), "w") as f:
    f.write("Machines\tskills/workflow-delivery\n")
rows = entry.features(feat, {})
check(len(rows) == 1 and rows[0].startswith("| Machines | https://example.test/milestone/23 | A second machine reaches the same working loop. |")
      and "`/workflow-delivery`:" in rows[0], "entry.features lists a pointer page's feature from its guide: %s" % rows)
none = build()
os.remove(os.path.join(none, "skills", "workflow-docs", "scripts", "spec_data.tsv"))
os.makedirs(os.path.join(none, ".loop"))
check(entry.features(none, {}) == [], "with no spec data a pointer-shaped page is no feature (entry.features unchanged)")

# build note 29 (console C26): the DOC-23 finding names its first three wrong IDs in a stable order (sorted), not in set order, so a toy that
# compares two runs of the docs check sees equal output; checked across hash seeds on this repo's real Home
import subprocess
SNIP = ("import sys; sys.path.insert(0, %r); import pageformat as pf; "
        "home = open(%r).read(); listing = open(%r).read(); "
        "ids = {'ZA-1', 'ZB-1', 'ZC-1', 'ZD-1', 'ZE-1', 'ZF-1', 'ZG-1', 'ZH-1'}; "
        "print([x[2] for x in pf.frontdoor('Home', home, listing, ids, 'Home', set()) if 'wrong' in str(x)])"
        % (os.path.join(root, "skills", "workflow-docs", "scripts"), os.path.join(root, "docs", "wiki", "Home.md"),
           os.path.join(root, "skills", "workflow-health", "references", "commands.md")))
outs = {subprocess.run([sys.executable, "-c", SNIP], capture_output=True, text=True, env=dict(os.environ, PYTHONHASHSEED=str(n))).stdout for n in (1, 2, 3, 4, 5)}
check(len(outs) == 1 and "ZA-1, ZB-1, ZC-1" in "".join(outs), "the DOC-23 'N wrong' sample is the same under every hash seed and sorted: %s" % [o[:140] for o in outs])

# build note 30 (reader ab94f6a934636aaf8, done line 3): every old ID of a listed page is on its pointer page and moved to exactly the IDs its old row names
def wrong_target(texts, data):
    texts["Machines.md"] = texts["Machines.md"].replace("- MCH-1: moved to MACH-1", "- MCH-1: moved to MACH-2")


def old_missing(texts, data):
    texts["Machines.md"] = texts["Machines.md"].replace("- MCH-3.1: moved to MACH-2\n", "")


def also_dropped(texts, data):
    data[:] = [("old\tMCH-1\tMACH-1,MACH-2\tMachines.md" if x.startswith("old\tMCH-1\t") else x) for x in data]


check("SPEC_OLD_UNRESOLVED" in codes(run(build(mutate=wrong_target))), "a pointer line that moves an old ID to another ID than its old row names is SPEC_OLD_UNRESOLVED")
check("SPEC_OLD_UNRESOLVED" in codes(run(build(mutate=old_missing))), "an old ID of a listed page that is missing from its pointer page is SPEC_OLD_UNRESOLVED")
check("SPEC_OLD_UNRESOLVED" in codes(run(build(mutate=also_dropped))), "an old ID whose row names two new IDs but whose pointer page names one is SPEC_OLD_UNRESOLVED")

# a repo with no spec_data.tsv (docs.py shipped to another repo, or the docs toy's scratch repos): line() must not crash
empty = tempfile.mkdtemp()
try:
    check(spec.line(empty) == "", "spec.line on a repo with no spec data returns an empty line, not a crash")
except TypeError as e:
    check(False, "spec.line on a repo with no spec data returns an empty line, not a crash: %s" % e)

# the real repo: 34 pages, 181 IDs, every old ID resolves, every old page a pointer (wiki present only after the build)
real = os.path.join(root, "docs", "wiki")
n = len([x for x in os.listdir(real) if re.match(r"spec-[A-Z]+\.md$", x)]) if os.path.isdir(real) else 0
check(n == 35, "the repo has 35 spec pages (found %d)" % n)
f = spec.check(root)
check(f == [] or all(x.startswith("NOTE") for x in f), "spec.check on the repo has no finding: %s" % f[:3])

print("FAIL=%d PASS=%d" % (len(failed), len(passed)))
sys.exit(1 if failed else 0)
