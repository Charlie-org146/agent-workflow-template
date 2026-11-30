#!/usr/bin/env python3
"""RED 6 (v110-system-map-2, TD2237): the marks step prints no page text, no scan result and no workflow command. Temp fixture repo, a stub gh.
Run: python3 dev/toy/test-sysmap-logs.py"""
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

fails = []
TMP = tempfile.mkdtemp(prefix="smlogs-")
SENTENCE = "UNIQUEPAGESENTENCE the marker sentence that must not be printed"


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


STUB = os.path.join(TMP, "gh_stub.py")
put(STUB, 'import os, sys\nif os.environ.get("FAKE_MODE") == "err":\n    sys.stderr.write("GHSECRETERR stderr text\\n")\n    sys.exit(1)\nsys.stdout.write(open(os.environ["FAKE_PRS"]).read())\n')
LAUNCH = os.path.join(TMP, "gh.cmd" if os.name == "nt" else "gh.sh")
put(LAUNCH, ('@"%s" "%s" %%*\r\n' % (sys.executable, STUB)) if os.name == "nt" else '#!/bin/sh\nexec "%s" "%s" "$@"\n' % (sys.executable, STUB))
os.chmod(LAUNCH, 0o755)
PRS = os.path.join(TMP, "prs.json")
put(PRS, json.dumps([{"number": 1, "headRefName": "loop/demo-a", "isCrossRepository": False, "url": "https://github.com/acme/toy/pull/1",
                      "files": [{"path": "docs/wiki/spec-AAA.md"}]}]))
CLEAN, HIT = os.path.join(TMP, "clean"), os.path.join(TMP, "hit")
put(CLEAN, "zzzunrelatedname\n")
put(HIT, "secretword\n")
BASE = dict(os.environ, LOOP_GH=LAUNCH, FAKE_PRS=PRS, LOOP_PRIVATE_NAMES=CLEAN, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="1",
            GIT_CONFIG_KEY_0="core.autocrlf", GIT_CONFIG_VALUE_0="false")


def fixture(task="Task one", home_extra=""):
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
        put("%s/docs/wiki/spec-%s.md" % (r, n), "<!-- workflow-docs -->\n# Page %s: what\nPrinciple: 1 Guided\n\n%s and more plain words so the page counts as written.\n" % (n, SENTENCE))
    put(r + "/.loop/config.json", '{"wiki_dir": "docs/wiki", "base": "main"}\n')
    put(r + "/.loop/docs.tsv", "# page\tpaths\nHome\tREADME.md\nspec-AAA\tcode.py\nspec-BBB\tcode.py\n")
    put(r + "/.loop/tasks/t1.md", "# %s\n\n- Goals: demo-a\n" % task)
    put(r + "/README.md", "# toy\n")
    put(r + "/code.py", "print(1)\n")
    put(r + "/docs/wiki/Home.md", "<!-- workflow-docs -->\n# Home\n\nThis is the toy home page and it has more than ten words of plain text.%s\n\n## System design\n\nIntro.\n" % home_extra)
    put(r + "/.loop/system-map.tsv", "setting\tgh_timeout\t20\nsetting\tscan_timeout\t60\nsystem\tone\tone.svg\tSystem one\tmap\nbox\tone\tspec-AAA\tL\nbox\tone\tspec-BBB\tL\n")
    sysmap.write_home(r)
    sh("git", "add", "-A", cwd=r)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=r)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=r)
    return r


def publish(r, **env):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, "docs.py"), "publish"], cwd=r, capture_output=True, text=True, env=dict(BASE, **env))


def said(out):
    return out.stdout + out.stderr


# a page with a marker sentence is published and the sentence is not printed
out = publish(fixture())
check(out.returncode == 0 and "PUBLISHED" in out.stdout, "setup publish failed: %s" % said(out)[-300:])
check("UNIQUEPAGESENTENCE" not in said(out), "a page's text was printed")
# a control character and :: in a task title: stripped, never printed as a workflow command
out = publish(fixture(task="Task ::notice x\x07y"))
check(out.returncode == 0 and "::" not in said(out) and "\x07" not in said(out), "a workflow command or control character was printed")
# a hit in main's own text: refused, the scan result is not printed, no matched text
r = fixture(home_extra=" secretword")
out = publish(r, LOOP_PRIVATE_NAMES=HIT)
check(out.returncode != 0, "a private name in Home was published")
check("secretword" not in said(out) and "matches list line" not in said(out) and "<private>" not in said(out), "the scan result or the matched text was printed")
# the scan class on a mark: all dropped, nothing printed
r = fixture(task="secretword task")
out = publish(r, LOOP_PRIVATE_NAMES=HIT)
check("secretword" not in said(out) and "matches list line" not in said(out), "a mark's scan result was printed")
# stderr from a failing gh never reaches the output
out = publish(fixture(), FAKE_MODE="err")
check(out.returncode == 0 and "GHSECRETERR" not in said(out), "stderr from a failing gh reached the output")
check(not re.search(r"[\x00-\x08\x0b-\x1f\x7f]", said(out)), "a control character is in the output")

print("FAIL" if fails else "PASS", "test-sysmap-logs: %d failures" % len(fails))
sys.exit(1 if fails else 0)
