#!/usr/bin/env python3
"""RED 3 (v110-system-map-2, done line 3): a feature an open goal changes is marked on its box and in Home's list, from a fake gh; any read or scan
failure drops all marks and says so. Temp fixture repos, a stub gh through LOOP_GH. Run: python3 dev/toy/test-sysmap-marks.py"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "workflow-docs", "scripts"))
sys.path.insert(0, SCRIPTS)
import sysmap  # noqa: E402
import sysmarks  # noqa: E402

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


TMP = tempfile.mkdtemp(prefix="smmarks-")
STUB = os.path.join(TMP, "gh_stub.py")
put(STUB, '''import json, os, sys, time
a = sys.argv[1:]
open(os.environ["FAKE_LOG"], "a").write(json.dumps(a) + " repo=" + os.environ.get("GH_REPO", "") + "\\n")
mode = os.environ.get("FAKE_MODE", "")
if a[:2] == ["pr", "list"]:
    if mode == "exit": sys.exit(1)
    if mode == "sleep": time.sleep(30)
    if mode == "junk": print("{not json"); sys.exit(0)
    sys.stdout.write(open(os.environ["FAKE_PRS"]).read()); sys.exit(0)
if a[:1] == ["api"]:
    t = json.load(open(os.environ["FAKE_TITLES"])); slug = a[-1].split("/goals/")[1].split(".md")[0]
    if slug in t: print(t[slug]); sys.exit(0)
    sys.exit(1)
sys.exit(2)
''')
LAUNCH = os.path.join(TMP, "gh.cmd" if os.name == "nt" else "gh.sh")
put(LAUNCH, ('@"%s" "%s" %%*\r\n' % (sys.executable, STUB)) if os.name == "nt" else '#!/bin/sh\nexec "%s" "%s" "$@"\n' % (sys.executable, STUB))
os.chmod(LAUNCH, 0o755)
os.environ.update(LOOP_GH=LAUNCH, FAKE_LOG=os.path.join(TMP, "gh.log"), FAKE_PRS=os.path.join(TMP, "prs.json"), FAKE_TITLES=os.path.join(TMP, "titles.json"),
                  LOOP_PRIVATE_NAMES=os.path.join(TMP, "no-such-list"))
os.environ.pop("FAKE_MODE", None)
CLEAN_LIST = os.path.join(TMP, "list-clean")
put(CLEAN_LIST, "zzzunrelatedname\n")
HIT_LIST = os.path.join(TMP, "list-hit")
put(HIT_LIST, "secretword\n")
put(os.environ["FAKE_TITLES"], "{}")
os.environ["LOOP_PRIVATE_NAMES"] = CLEAN_LIST

MAP = ["setting\tgh_timeout\t5", "setting\tscan_timeout\t60", "system\tone\tone.svg\tSystem one\tmap", "box\tone\tspec-AAA\tL", "box\tone\tspec-BBB\tL",
       "path\tspec-BBB\tsrc", "path\tspec-BBB\t:(exclude)src/skip.py"]
URL = "https://github.com/acme/toy/pull/"


def fixture(rows=MAP):
    r = tempfile.mkdtemp(prefix="smrepo-", dir=TMP)
    sh("git", "init", "-q", "-b", "main", r)
    sh("git", "remote", "add", "origin", "https://github.com/acme/toy.git", cwd=r)
    for n in ("AAA", "BBB"):
        put("%s/docs/wiki/spec-%s.md" % (r, n), "# Page %s: what\nPrinciple: 1 Guided\n" % n)
    put(r + "/.loop/config.json", '{"wiki_dir": "docs/wiki"}\n')
    put(r + "/.loop/tasks/t1.md", "# Task one\n\n- Goals: demo-a, demo-c\n")
    put(r + "/docs/wiki/Home.md", "# Home\n\n## System design\n\nIntro.\n")
    put(r + "/.loop/system-map.tsv", "\n".join(rows) + "\n")
    sysmap.write_home(r)
    sh("git", "add", "-A", cwd=r)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=r)
    return r


def pr(branch, files, n=1, url=None, fork=False):
    return {"number": n, "headRefName": branch, "isCrossRepository": fork, "url": url or URL + str(n), "files": [{"path": f} for f in files]}


def texts(prs, root=None, mode=None, rows=MAP, old=None):
    put(os.environ["FAKE_PRS"], json.dumps(prs))
    os.environ.pop("FAKE_MODE", None)
    if mode:
        os.environ["FAKE_MODE"] = mode
    root = root or fixture(rows)
    over = sysmarks.marked(root)
    return {k: f((old or {}).get(k)) for k, f in over.items()}, root


A = "docs/wiki/spec-AAA.md"
t, r = texts([pr("loop/demo-a", [A])])
check("demo-a: Task one" in t["Home"] and "demo-a: Task one" in t["one.svg"], "a PR that changes a feature page does not mark Home and the picture")
check("Marks read" in t["Home"] and "Marks read" in t["one.svg"], "no Marks read line")
check("[AAA](spec-AAA) (demo-a: Task one)" in t["Home"] and "[BBB](spec-BBB) (" not in t["Home"], "the mark is on the wrong feature")
check("demo-a" not in open(r + "/docs/wiki/Home.md", encoding="utf-8").read(), "main's Home was marked")
check(sysmarks.main_root(r) == os.path.normpath(r) or os.path.samefile(sysmarks.main_root(r), r), "the main root is not found")
log = open(os.environ["FAKE_LOG"]).read()
check("GH_REPO" not in log and "repo=acme/toy" in log and '"pr", "list", "--state", "open"' in log.replace("'", '"'), "the gh call lacks the open state or the repo")

# merged or closed: gone at the next publish (an empty list is a real 'no open goals')
t2, _ = texts([], root=r)
check("demo-a" not in t2["Home"] and "Marks read" in t2["Home"], "a closed PR still marks")
# a second read with the same marks changes nothing but the time value
later = {k: v for k, v in t.items()}
os.environ["FAKE_PRS"] = os.environ["FAKE_PRS"]
sysmarks.now = lambda: "2031-02-03 04:05"
t3, _ = texts([pr("loop/demo-a", [A])], root=r, old=later)
sysmarks.now = lambda: "2026-11-30 01:00"
check(t3 == later, "an unchanged read is not NO CHANGE: only the time value differs")
# success then failure, and failure then success, change the text
t4, _ = texts([], root=r, mode="exit", old=later)
check("Marks unavailable since" in t4["Home"] and t4["Home"] != later["Home"], "success then failure does not publish")
t5, _ = texts([pr("loop/demo-a", [A])], root=r, old=t4)
check("Marks read" in t5["Home"], "failure then success does not publish")
# the first failure date is kept while the failure continues, even with a change elsewhere
old_fail = {k: re.sub(r"Marks unavailable since [0-9-]+", "Marks unavailable since 2026-01-02", v) for k, v in t4.items()}
t6, _ = texts([], root=r, mode="exit", old=old_fail)
check(t6 == old_fail, "a second failure moved the first failure date")
changed_home = dict(old_fail, Home=old_fail["Home"] + "x")
t7, _ = texts([], root=r, mode="exit", old=changed_home)
check("since 2026-01-02" in t7["Home"] and "since 2026-01-02" in t7["one.svg"], "a change elsewhere during an outage moved the date")

# 100 files: named, not mapped
t, _ = texts([pr("loop/demo-big", ["f%d" % i for i in range(99)] + [A])])
check("demo-big touches 100 files or more, not mapped" in t["Home"] and "(demo-big" not in t["Home"], "a 100-file PR is not named as not mapped")
# deleted file and a rename (new path only)
t, _ = texts([pr("loop/demo-d", ["src/gone.py"]), pr("loop/demo-r", ["src/new.py"], 2)])
check("demo-d" in t["one.svg"] and "demo-r" in t["one.svg"], "a deleted file or a rename does not mark")
# the excluded path marks nothing
t, _ = texts([pr("loop/demo-x", ["src/skip.py"])])
check("demo-x" not in t["Home"], "a PR that changes only an excluded file marks")
# fork skipped; no goal file counted; duplicate slug once; another name via the goal file; .plan.md and .design.md do not match
t, _ = texts([pr("loop/demo-f", [A], 3, fork=True), pr("feature/x", [A], 4), pr("other", [".loop/goals/demo-g.md", ".loop/goals/demo-g.plan.md", A], 5),
              pr("loop/demo-dup", [A], 6), pr("loop/demo-dup", ["src/b.py"], 7)])
check("demo-f" not in t["Home"], "a fork was marked")
check("1 open pull requests have no goal file" in t["Home"], "a PR with no goal file is not counted")
check("demo-g: no task" in t["one.svg"] and t["one.svg"].count("demo-dup") == 2, "slug from the goal file, or a duplicate slug, is wrong")
check("demo-g.plan" not in t["Home"], "a .plan.md file made a slug")
# tasks: task file, then the title pattern, then no task; a failed title read is 'no task', not unavailable
put(os.environ["FAKE_TITLES"], json.dumps({"demo-t": "# Goal (V1.1.0 task 7, x)"}))
t, _ = texts([pr("loop/demo-a", [A]), pr("loop/demo-t", [A], 2), pr("loop/demo-n", [A], 3)])
check("demo-a: Task one" in t["Home"] and "demo-t: Task 7" in t["Home"] and "demo-n: no task" in t["Home"], "the task sources are wrong")
# escaping
put(os.environ["FAKE_TITLES"], json.dumps({"demo-e": "# Goal (v1.1.0 Task 1"}))
t, _ = texts([pr("loop/demo-e", [A])])
check("<svg" in t["one.svg"] and t["one.svg"].count("<svg") == 1, "svg broken")
r8 = fixture()
put(r8 + "/.loop/tasks/t2.md", "# Task <b> & [x]\n\n- Goals: demo-esc\n")
t, _ = texts([pr("loop/demo-esc", [A])], root=r8)
check("&lt;b&gt; &amp;" in t["one.svg"] and "<b>" not in t["one.svg"], "a task title is not escaped in the picture")

# the read-failure class: each publishes no marks, says so, in Home and the picture
for mode, prs in (("exit", []), ("junk", []), ("", {"a": 1}), ("", [pr("loop/x", [A], i) for i in range(300)]), ("sleep", []), ("", [pr("loop/x", [A], 1, url="https://github.com/other/repo/pull/1")])):
    t, _ = texts(prs, mode=mode)
    check("Marks unavailable since" in t["Home"] and "Marks unavailable since" in t["one.svg"] and "(loop" not in t["Home"], "read failure %r %s is not unavailable" % (mode, type(prs).__name__))
os.environ["LOOP_GH"] = os.path.join(TMP, "no-such-gh")
t, _ = texts([])
check("Marks unavailable since" in t["Home"], "gh not installed is not unavailable")
os.environ["LOOP_GH"] = LAUNCH

# the scan class: all marks dropped, nothing printed
put(os.environ["FAKE_TITLES"], "{}")
r9 = fixture()
put(r9 + "/.loop/tasks/t3.md", "# secretword task\n\n- Goals: demo-s\n")
os.environ["LOOP_PRIVATE_NAMES"] = HIT_LIST
t, _ = texts([pr("loop/demo-s", [A]), pr("loop/demo-a", [A], 2)], root=r9)
check("Marks unavailable since" in t["Home"] and "demo-a" not in t["Home"] and "secretword" not in t["Home"] + t["one.svg"], "a private-name title did not drop all marks")
os.environ["LOOP_PRIVATE_NAMES"] = os.path.join(TMP, "no-such-list")
t, _ = texts([pr("loop/demo-a", [A])])
check("Marks unavailable since" in t["Home"], "PRIVATE_LIST (a missing list) did not drop the marks")
os.environ["LOOP_PRIVATE_NAMES"] = CLEAN_LIST
t, _ = texts([pr("loop/demo-a", [A])])
check("demo-a" in t["Home"], "a clean scan dropped the marks")
# a hit in main's own Home refuses the publish
r10 = fixture()
put(r10 + "/docs/wiki/Home.md", open(r10 + "/docs/wiki/Home.md", encoding="utf-8").read() + "\nsecretword\n")
os.environ["LOOP_PRIVATE_NAMES"] = HIT_LIST
try:
    texts([], root=r10)
    check(False, "a private name in main's Home did not refuse")
except SystemExit as stop:
    check("secretword" not in str(stop) and "REFUSED" in str(stop), "the refusal is wrong or prints the name")
os.environ["LOOP_PRIVATE_NAMES"] = CLEAN_LIST
# a bare repository with worktrees: no main root, so no marks
try:
    sysmarks.main_root(tempfile.mkdtemp(prefix="smnone-", dir=TMP))
    check(False, "a folder that is not a repository gave a main root")
except sysmarks.Down:
    pass
# a repo with no map file is untouched
r11 = fixture()
os.remove(r11 + "/.loop/system-map.tsv")
check(sysmarks.marked(r11) == {}, "no map file gave overrides")

print("FAIL" if fails else "PASS", "test-sysmap-marks: %d failures" % len(fails))
sys.exit(1 if fails else 0)
