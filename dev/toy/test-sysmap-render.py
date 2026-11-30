#!/usr/bin/env python3
"""RED 1 (v110-system-map-2, done line 1): a map file that names two systems makes one picture each and a Home block, nothing typed by hand.
Runs on a temp fixture repo, on LF and on CRLF text. Run: python3 dev/toy/test-sysmap-render.py"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "..", "skills", "workflow-docs", "scripts")
sys.path.insert(0, SCRIPTS)
import sysmap  # noqa: E402

fails = []


def check(ok, what):
    if not ok:
        fails.append(what)
        print("FAIL " + what)


MAP = """setting\tgh_timeout\t120
setting\tscan_timeout\t300
system\tone\tone.svg\tSystem one\tprinciple
system\ttwo\ttwo.svg\tSystem two\tmap
box\tone\tspec-AAA\t
box\tone\tspec-BBB\t
box\tone\tspec-CCC\t
box\ttwo\tspec-AAA\tLane x
box\ttwo\tspec-BBB\tLane x
box\ttwo\tspec-CCC\tLane y
flow\tone\tspec-AAA\tspec-BBB\tfirst
flow\ttwo\tspec-AAA\tspec-CCC\tsecond
"""
HOME = "# Home\n\n## System design\n\nIntro.\n\n![System design, by principle: old](system-design-by-principle.svg)\n\n![System design, by feature: old](system-design-by-feature.svg)\n\n## Next\n"


def fixture(nl="\n", with_map=True):
    root = tempfile.mkdtemp(prefix="sysmap-")
    d = os.path.join(root, "docs", "wiki")
    os.makedirs(d)
    os.makedirs(os.path.join(root, ".loop"))
    for name, p in (("AAA", "1 Guided"), ("BBB", "1 Guided"), ("CCC", "2 Sensed")):
        put(os.path.join(d, "spec-%s.md" % name), "# Page %s: what\nPrinciple: %s\n" % (name, p), nl)
    put(os.path.join(d, "Home.md"), HOME, nl)
    put(os.path.join(root, ".loop", "config.json"), '{"wiki_dir": "docs/wiki"}\n', nl)
    if with_map:
        put(os.path.join(root, ".loop", "system-map.tsv"), MAP, nl)
    return root


def put(path, text, nl="\n"):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text.replace("\n", nl))


def get(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8", newline="") as fh:
        return fh.read().replace("\r\n", "\n")


for nl in ("\n", "\r\n"):
    root = fixture(nl)
    tag = "CRLF" if nl == "\r\n" else "LF"
    held = {f: get(root, f) for f in ("docs/wiki/Home.md",)}
    check(sysmap.write_home(root, True) and get(root, "docs/wiki/Home.md") == held["docs/wiki/Home.md"], "%s: check mode wrote or found nothing stale" % tag)
    check(not os.path.exists(os.path.join(root, "docs/wiki/one.svg")), "%s: check mode wrote a picture" % tag)
    sysmap.write_home(root)
    one, two, home = (get(root, "docs/wiki/" + f) for f in ("one.svg", "two.svg", "Home.md"))
    check(one.startswith(sysmap.MARK) and two.startswith(sysmap.MARK), "%s: a picture lacks the marker comment" % tag)
    check(len(re.findall(r'<rect x="\d+" y="\d+" width="\d+" height="\d+" rx="6"', one)) == 3, "%s: one picture does not hold a box per box row" % tag)
    check(one.count('class="a"') == 1 and two.count('class="a"') == 1, "%s: not an arrow per flow row" % tag)
    check("old" not in home and home.count("one.svg") == 1 and home.count("two.svg") == 1, "%s: Home does not embed each picture once" % tag)
    check("1 Guided" in one and "2 Sensed" in one and "Lane x" in two, "%s: lanes are not the Principle lines and the lane names" % tag)
    check(sysmap.problems(root) == [], "%s: problems not empty after a write: %s" % (tag, sysmap.problems(root)))
    sysmap.write_home(root)
    sysmap.write_home(root)
    check(sysmap.problems(root) == [] and get(root, "docs/wiki/Home.md") == home, "%s: a second and third write changed something" % tag)
    check(sysmap.draw(root, sysmap.parse(root), "one", "System one") == one, "%s: two renders differ" % tag)
    # editing the map file changes the pictures and nothing else
    put(os.path.join(root, ".loop", "system-map.tsv"), MAP + "flow\tone\tspec-BBB\tspec-CCC\tthird\n", nl)
    check(sysmap.problems(root) and sysmap.problems(root)[0][0] == "STALE", "%s: a changed map file is not stale" % tag)
    sysmap.write_home(root)
    check(get(root, "docs/wiki/one.svg").count('class="a"') == 2 and get(root, "docs/wiki/two.svg") == two, "%s: the edit changed more than its picture" % tag)
    # a hand-edited picture or Home block is stale; a map with no block on Home is stale
    put(os.path.join(root, "docs/wiki/two.svg"), two + "<!-- hand -->", nl)
    check([p[1] for p in sysmap.problems(root)] == ["docs/wiki\\two.svg"] or [p[1] for p in sysmap.problems(root)] == ["docs/wiki/two.svg"], "%s: a hand-edited picture is not named" % tag)
    sysmap.write_home(root)
    put(os.path.join(root, "docs/wiki/Home.md"), HOME, nl)
    check(any(p[1].endswith("Home.md") for p in sysmap.problems(root)), "%s: a map with no block on Home passes" % tag)

# a repo with no map file is untouched
root = fixture(with_map=False)
check(sysmap.write_home(root) == [] and get(root, "docs/wiki/Home.md") == HOME and sysmap.problems(root) == [], "no map file: not untouched or not quiet")

# bad names: nothing is written, not even for the good rows
BAD = {"folder": "system\ttwo\tsub/two.svg\tSystem two\tmap", "dotdot": "system\ttwo\t../two.svg\tSystem two\tmap", "not svg": "system\ttwo\tHome.md\tSystem two\tmap",
       "dup": "system\ttwo\tone.svg\tSystem two\tmap", "slash name": "system\ta/b\ttwo.svg\tSystem two\tmap"}
for what, row in BAD.items():
    root = fixture()
    text = get(root, ".loop/system-map.tsv").replace("system\ttwo\ttwo.svg\tSystem two\tmap", row)
    put(os.path.join(root, ".loop", "system-map.tsv"), text)
    check(sysmap.write_home(root) == [] and not os.path.exists(os.path.join(root, "docs/wiki/one.svg")), "bad row (%s): something was written" % what)
    check(sysmap.problems(root), "bad row (%s): no finding" % what)
root = fixture()
put(os.path.join(root, "docs/wiki/two.svg"), "<svg>mine</svg>")
check(sysmap.write_home(root) == [] and get(root, "docs/wiki/two.svg") == "<svg>mine</svg>", "an unmarked existing picture was overwritten")
root = fixture()
put(os.path.join(root, "docs/wiki/system-design-by-principle.svg"), "<svg>old</svg>")
put(os.path.join(root, ".loop", "system-map.tsv"), MAP.replace("one.svg", "system-design-by-principle.svg"))
sysmap.write_home(root)
check(get(root, "docs/wiki/system-design-by-principle.svg").startswith(sysmap.MARK), "a legacy unmarked picture was not replaced")

# a page with no Principle line fails in the principle system, naming the page
root = fixture()
put(os.path.join(root, "docs/wiki/spec-CCC.md"), "# Page CCC: what\n")
check(any("spec-CCC" in p[2] for p in sysmap.problems(root)), "a page with no Principle line is not named")

# --help runs alone from a copy of the script's folder
copy = tempfile.mkdtemp(prefix="sysmap-help-")
for f in os.listdir(SCRIPTS):
    if f.endswith(".py"):
        with open(os.path.join(SCRIPTS, f), "rb") as a, open(os.path.join(copy, f), "wb") as b:
            b.write(a.read())
out = subprocess.run([sys.executable, os.path.join(copy, "sysmap.py"), "--help"], capture_output=True, text=True, cwd=tempfile.gettempdir())
check(out.returncode == 0 and "system-map" in out.stdout, "--help did not run alone")

print("FAIL" if fails else "PASS", "test-sysmap-render: %d failures" % len(fails))
sys.exit(1 if fails else 0)
