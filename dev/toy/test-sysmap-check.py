#!/usr/bin/env python3
"""RED 2 (v110-system-map-2, done line 2): a feature page or spec page in no box, or in two, fails the docs check and names the page.
Temp fixture repos with a bare wiki. Run: python3 dev/toy/test-sysmap-check.py"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "workflow-docs", "scripts"))
sys.path.insert(0, SCRIPTS)
import sysmap  # noqa: E402

fails = []


def check(ok, what):
    if not ok:
        fails.append(what)
        print("FAIL " + what)


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


MAP = ["setting\tgh_timeout\t120", "setting\tscan_timeout\t300",
       "system\tone\tone.svg\tSystem one\tmap", "system\ttwo\ttwo.svg\tSystem two\tmap",
       "box\tone\tspec-AAA\tL", "box\tone\tspec-BBB\tL", "box\ttwo\tspec-AAA\tL", "box\ttwo\tspec-BBB\tL"]


def fixture(rows=MAP, feature=False):
    t = tempfile.mkdtemp(prefix="smcheck-")
    for n in ("origin", "origin.wiki"):
        sh("git", "init", "-q", "--bare", "-b", "main", "%s/%s.git" % (t, n))
    r = t + "/repo"
    sh("git", "clone", "-q", t + "/origin.git", r)
    for name in ("AAA", "BBB"):
        put("%s/docs/wiki/spec-%s.md" % (r, name), "# Page %s: what\nPrinciple: 1 Guided\n" % name)
    put(r + "/.loop/config.json", '{"wiki_dir": "docs/wiki", "base": "main"}\n')
    put(r + "/.loop/docs.tsv", "# page\tpaths\nHome\tREADME.md\n" + ("Feat\tcode.py\n" if feature else ""))
    put(r + "/README.md", "# toy\n")
    put(r + "/code.py", "print(1)\n")
    put(r + "/docs/wiki/Home.md", "<!-- workflow-docs -->\n# Home\n\n## System design\n\nIntro.\n\n![System design, by principle: o](system-design-by-principle.svg)\n")
    if feature:
        put(r + "/docs/wiki/Feat.md", "<!-- workflow-docs -->\n# Feat\n\nRuns `code.py` to print the number one for anyone who wants to see the toy work today.\n")
    put(r + "/.loop/system-map.tsv", "\n".join(rows) + "\n")
    sysmap.write_home(r)
    sh("git", "add", "-A", cwd=r)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=r)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=r)
    return r


def names(root):
    return [p[2] for p in sysmap.problems(root)]


def said(root, *words):
    return any(all(w in n for w in words) for n in names(root))


r = fixture()
check(sysmap.problems(r) == [], "a map that places every page once in each system has findings: %s" % names(r))
# a page in no box of one system names the page and the system
put(r + "/.loop/system-map.tsv", "\n".join(MAP[:-1]) + "\n")
check(said(r, "spec-BBB", "two", "no box"), "a page in no box does not name the page and the system")
# a page listed twice in one box
put(r + "/.loop/system-map.tsv", "\n".join(MAP + ["box\tone\tspec-AAA\tL"]) + "\n")
check(said(r, "spec-AAA", "2 times"), "a page listed twice is not named")
# a box naming a missing page
put(r + "/.loop/system-map.tsv", "\n".join(MAP + ["box\tone\tspec-ZZZ\tL"]) + "\n")
check(said(r, "spec-ZZZ", "not a page"), "a box naming a missing page is not named")
# a page found by both sources (feature page that is also in the wiki folder) counts once
r2 = fixture(MAP + ["box\tone\tFeat\tL", "box\ttwo\tFeat\tL"], feature=True)
check(sysmap.problems(r2) == [], "a feature page boxed in each system fails: %s" % names(r2))
check(sysmap.pages(r2).count("Feat") <= 1, "a page is counted twice")
# a non-spec feature box with no code path fails
put(r2 + "/.loop/docs.tsv", "# page\tpaths\nHome\tREADME.md\nFeat\t\n")
check(said(r2, "Feat", "no code path"), "a feature box with no code path passes: %s" % names(r2))
# invalid timeouts
for bad in ("setting\tgh_timeout\t0", "setting\tgh_timeout\tx", "setting\tscan_timeout\t601"):
    rows = [x for x in MAP if x.split("\t")[1:2] != [bad.split("\t")[1]]] + [bad]
    r3 = fixture(rows)
    check(said(r3, bad.split("\t")[1], "1 to 600"), "%s is not refused" % bad)
r3 = fixture([x for x in MAP if "scan_timeout" not in x])
check(said(r3, "scan_timeout"), "a missing scan_timeout row is not refused")
# a missing map file: an ERROR after it shipped (Home carries the block), nothing when it never did
r4 = fixture()
os.remove(r4 + "/.loop/system-map.tsv")
check([p[0] for p in sysmap.problems(r4)] == ["STALE"], "a shipped map that went missing is not an error: %s" % sysmap.problems(r4))
r5 = fixture()
for f in ("one.svg", "two.svg"):
    os.remove("%s/docs/wiki/%s" % (r5, f))
os.remove(r5 + "/.loop/system-map.tsv")
put(r5 + "/docs/wiki/Home.md", "<!-- workflow-docs -->\n# Home\n\n## System design\n\nIntro.\n")
check(sysmap.problems(r5) == [], "a repo with no map file, no block and no pictures is not quiet: %s" % sysmap.problems(r5))
# the same repo with a map file is checked again: a page in no box fails
put(r5 + "/.loop/system-map.tsv", chr(10).join(MAP[:-1]) + chr(10))
check(said(r5, "spec-BBB", "no box"), "a repo with a map file is not checked")
# docs.py check: the finding prints, survives --own and spec.quiet, and the exit code is 1; publish refuses on it
r6 = fixture(feature=True)
docs = [sys.executable, os.path.join(SCRIPTS, "docs.py")]
put(r6 + "/.loop/system-map.tsv", "\n".join(MAP[:-1]) + "\n")
for extra in ([], ["--own", "x"]):
    out = subprocess.run(docs + ["check"] + extra, cwd=r6, capture_output=True, text=True)
    check("spec-BBB" in out.stdout and out.returncode == 1, "docs.py check %s does not fail naming the page: %s" % (extra, out.stdout[-300:]))
pub = subprocess.run(docs + ["publish", "--dry-run"], cwd=r6, capture_output=True, text=True)
check(pub.returncode != 0 and "spec-BBB" in pub.stdout, "publish does not refuse on a page in no box: %s" % pub.stdout[-300:])
# the findings survive spec.quiet
import spec  # noqa: E402
item = ("STALE", sysmap.MAP, "spec-BBB is in no box of system two")
check(item in spec.quiet(r6, [item]), "spec.quiet dropped the finding")
# a repo with no map file still publishes
r7 = fixture(feature=True)
os.remove(r7 + "/.loop/system-map.tsv")
put(r7 + "/docs/wiki/Home.md", "<!-- workflow-docs -->\n# Home\n\n## System design\n\nIntro.\n")
for f in ("one.svg", "two.svg"):
    if os.path.exists("%s/docs/wiki/%s" % (r7, f)):
        os.remove("%s/docs/wiki/%s" % (r7, f))
out = subprocess.run(docs + ["publish", "--dry-run"], cwd=r7, capture_output=True, text=True)
check("sysmap" not in out.stdout.lower() and "system-map" not in out.stdout, "a repo with no map file is refused for the map: %s" % out.stdout[-300:])

# a Home with no System design section cannot hold the block: the check fails
r8 = fixture()
put(r8 + "/docs/wiki/Home.md", "# Home\n")
check(any(p[1] == "Home.md" for p in sysmap.problems(r8)), "a Home with no place for the block passes")
# pathspec magic other than :(exclude) is refused, naming the page
r9 = fixture(MAP + ["path\tspec-AAA\t:!src/skip.py"])
check(said(r9, "spec-AAA", "pathspec magic"), "a :! path row is ignored")

# a flow needs two different boxes of its system; a path row is a plain forward-slash path
r10 = fixture(MAP + ["flow\tone\tspec-AAA\tspec-ZZZ\tx"])
check(said(r10, "spec-ZZZ", "two different boxes"), "a flow to a page that is not a box passes")
r11 = fixture(MAP + ["flow\tone\tspec-AAA\tspec-AAA\tx"])
check(said(r11, "spec-AAA", "two different boxes"), "a flow from a box to itself passes")
r12 = fixture(MAP + ["path\tspec-AAA\tsrc\\x.py"])
check(said(r12, "spec-AAA", "forward-slash"), "a backslash path row passes")

print("FAIL" if fails else "PASS", "test-sysmap-check: %d failures" % len(fails))
sys.exit(1 if fails else 0)
