#!/usr/bin/env python3
"""RED 4 (v110-system-map-2, done line 3): the marks are written into the published wiki copy only, never into main's files, through both
publish entry points (docs.py publish and wiki.py's merge path), and a second publish changes nothing.
Temp fixture repo, a local bare wiki, a stub gh through LOOP_GH. Run: python3 dev/toy/test-sysmap-publish.py"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "workflow-docs", "scripts"))
RELEASE = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "workflow-release", "scripts"))
sys.path.insert(0, SCRIPTS)
import sysmap  # noqa: E402

fails = []
TMP = tempfile.mkdtemp(prefix="smpub-")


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


def get(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


STUB = os.path.join(TMP, "gh_stub.py")
put(STUB, 'import os, sys\nif sys.argv[1:3] == ["pr", "list"]:\n    sys.stdout.write(open(os.environ["FAKE_PRS"]).read())\n    sys.exit(0)\nsys.exit(1)\n')
LAUNCH = os.path.join(TMP, "gh.cmd" if os.name == "nt" else "gh.sh")
put(LAUNCH, ('@"%s" "%s" %%*\r\n' % (sys.executable, STUB)) if os.name == "nt" else '#!/bin/sh\nexec "%s" "%s" "$@"\n' % (sys.executable, STUB))
os.chmod(LAUNCH, 0o755)
PRS = os.path.join(TMP, "prs.json")
put(PRS, json.dumps([{"number": 1, "headRefName": "loop/demo-a", "isCrossRepository": False, "url": "https://github.com/acme/toy/pull/1",
                      "files": [{"path": "docs/wiki/spec-AAA.md"}]}]))
put(os.path.join(TMP, "list"), "zzzunrelatedname\n")
ENV = dict(os.environ, LOOP_GH=LAUNCH, FAKE_PRS=PRS, LOOP_PRIVATE_NAMES=os.path.join(TMP, "list"), GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.autocrlf", GIT_CONFIG_VALUE_0="false")
os.environ.update(ENV)

MAP = ["setting\tgh_timeout\t20", "setting\tscan_timeout\t60", "system\tone\tone.svg\tSystem one\tmap", "box\tone\tspec-AAA\tL", "box\tone\tspec-BBB\tL", "box\tone\tFeat\tL"]
SVG = '<svg xmlns="http://www.w3.org/2000/svg"><title>third</title></svg>\n'


def fixture():
    t = tempfile.mkdtemp(prefix="fx-", dir=TMP)
    for n in ("origin", "origin.wiki"):
        sh("git", "init", "-q", "--bare", "-b", "main", "%s/%s.git" % (t, n))
    seed = t + "/seed"
    sh("git", "clone", "-q", t + "/origin.wiki.git", seed)
    put(seed + "/Seed.md", "seed\n")
    sh("git", "add", "-A", cwd=seed)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "s", cwd=seed)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=seed)
    r = t + "/repo"
    sh("git", "init", "-q", "-b", "main", r)
    sh("git", "remote", "add", "origin", "https://github.com/acme/toy.git", cwd=r)
    sh("git", "config", "url.%s/origin.git.insteadOf" % t.replace("\\", "/"), "https://github.com/acme/toy.git", cwd=r)
    for n in ("AAA", "BBB"):
        put("%s/docs/wiki/spec-%s.md" % (r, n), "<!-- workflow-docs -->\n# Page %s: what\nPrinciple: 1 Guided\n\nThis toy page says what the feature does in more than ten plain words for the docs check.\n" % n)
    put(r + "/.loop/config.json", '{"wiki_dir": "docs/wiki", "base": "main"}\n')
    put(r + "/.loop/docs.tsv", "# page\tpaths\nHome\tREADME.md\nFeat\tcode.py\nspec-AAA\tcode.py\nspec-BBB\tcode.py\n")
    put(r + "/README.md", "# toy\n")
    put(r + "/code.py", "print(1)\n")
    put(r + "/docs/wiki/Feat.md", "<!-- workflow-docs -->\n# Feat\n\nRuns `code.py` to print the number one, and embeds a picture.\n\n![third](third.svg)\n")
    put(r + "/docs/wiki/third.svg", SVG)
    put(r + "/docs/wiki/Home.md", "<!-- workflow-docs -->\n# Home\n\nThis is the toy home page and it has more than ten words of plain text.\n\n## System design\n\nIntro.\n")
    put(r + "/.loop/system-map.tsv", "\n".join(MAP) + "\n")
    sysmap.write_home(r)
    sh("git", "add", "-A", cwd=r)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=r)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=r)
    return t, r


def wiki(t):
    d = tempfile.mkdtemp(prefix="wk-", dir=TMP)
    sh("git", "clone", "-q", t + "/origin.wiki.git", d)
    return d


def publish(r, *a):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, "docs.py"), "publish", *a], cwd=r, capture_output=True, text=True)


t, r = fixture()
files_before = {n for n in os.listdir(r + "/docs/wiki")}
head_before = sh("git", "rev-parse", "HEAD", cwd=r).stdout
dry = publish(r, "--dry-run")
check(dry.returncode == 0 and "DRY RUN" in dry.stdout, "the dry run failed: %s %s" % (dry.stdout[-200:], dry.stderr[-200:]))
check("Seed.md" not in dry.stdout and not os.path.exists(wiki(t) + "/Home.md"), "the dry run wrote a mark")
out = publish(r)
check(out.returncode == 0 and "PUBLISHED" in out.stdout, "publish failed: %s %s" % (out.stdout[-300:], out.stderr[-300:]))
w = wiki(t)
check("demo-a: no task" in get(w + "/Home.md") or "demo-a" in get(w + "/Home.md"), "the wiki Home is not marked")
check("demo-a" in get(w + "/one.svg") and "Marks read" in get(w + "/one.svg"), "the wiki picture is not marked")
check("demo-a" not in get(r + "/docs/wiki/Home.md") and "demo-a" not in get(r + "/docs/wiki/one.svg"), "main's files carry a mark")
check(sh("git", "status", "--porcelain", cwd=r).stdout.strip() == "" and sh("git", "rev-parse", "HEAD", cwd=r).stdout == head_before, "publish changed main's tree or HEAD")
check(get(w + "/third.svg") == SVG, "a third picture was marked")
check({n for n in os.listdir(w) if n != ".git"} == {"Seed.md", "Home.md", "Feat.md", "spec-AAA.md", "spec-BBB.md", "one.svg", "third.svg"}, "the wiki holds a file the loop did not copy: %s" % sorted(os.listdir(w)))
check(files_before == set(os.listdir(r + "/docs/wiki")), "publish added or removed a file in main")
# a second publish is NO CHANGE, exit 0; the dry run writes no WOULD WRITE for Home
second = publish(r)
check(second.returncode == 0 and "NO CHANGE" in second.stdout, "a second publish is not NO CHANGE: %s" % second.stdout[-200:])
dry2 = publish(r, "--dry-run")
check("WOULD WRITE Home" not in dry2.stdout and "NO CHANGE" in dry2.stdout, "the dry run says WOULD WRITE Home on an unchanged wiki")
# the open goal merges: the mark is gone at the next publish
put(PRS, "[]")
third = publish(r)
check(third.returncode == 0 and "demo-a" not in get(wiki(t) + "/Home.md"), "a merged goal's mark stays")
put(PRS, json.dumps([{"number": 1, "headRefName": "loop/demo-a", "isCrossRepository": False, "url": "https://github.com/acme/toy/pull/1", "files": [{"path": "docs/wiki/spec-AAA.md"}]}]))

# a first publish over unmarked wiki copies of the two pictures succeeds (the legacy case)
t2, r2 = fixture()
w2 = wiki(t2)
put(w2 + "/one.svg", "<svg>old unmarked</svg>\n")
sh("git", "add", "-A", cwd=w2)
sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "old", cwd=w2)
sh("git", "push", "-q", "origin", "HEAD:main", cwd=w2)
first = publish(r2)
check(first.returncode == 0 and "demo-a" in get(wiki(t2) + "/one.svg"), "a first publish over an unmarked picture failed: %s" % first.stdout[-200:])

# main's Home without the block stops the publish before any push
t3, r3 = fixture()
put(r3 + "/docs/wiki/Home.md", "<!-- workflow-docs -->\n# Home\n\n## System design\n\nIntro.\n")
sh("git", "add", "-A", cwd=r3)
sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "no block", cwd=r3)
blocked = publish(r3)
check(blocked.returncode != 0 and "Home.md" not in os.listdir(wiki(t3)), "a Home with no block was published: %s" % blocked.stdout[-200:])

# the merge path: wiki.py publishes from a clean checkout of origin/<base> in a detached worktree
t4, r4 = fixture()
sys.path.insert(0, RELEASE)
import wiki as wikimod  # noqa: E402
cwd = os.getcwd()
os.chdir(r4)
try:
    sys.argv = ["wiki"]
    err = wikimod.publish(r4, {"base": "main", "wiki_dir": "docs/wiki"}, "demo")
except SystemExit as stop:
    err = "exit %s" % stop
finally:
    os.chdir(cwd)
check(err == "", "wiki.py publish failed: %s" % err)
check("demo-a" in get(wiki(t4) + "/Home.md") and "demo-a" in get(wiki(t4) + "/one.svg"), "the merge path did not publish the marks")
check("demo-a" not in get(r4 + "/docs/wiki/Home.md"), "the merge path marked main's Home")

print("FAIL" if fails else "PASS", "test-sysmap-publish: %d failures" % len(fails))
sys.exit(1 if fails else 0)
