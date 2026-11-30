#!/usr/bin/env python3
"""RED 5 (v110-system-map-2, done line 4): the refresh and the publish make no model call and open no pull request. Every program they start is
recorded in-process (subprocess.run and Popen are patched) on a fixture repo. Run: python3 dev/toy/test-sysmap-noai.py"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(HERE, "..", "..", "skills", "workflow-docs", "scripts"))
sys.path.insert(0, SCRIPTS)
import sysmap  # noqa: E402

fails = []
TMP = tempfile.mkdtemp(prefix="smnoai-")
REAL_RUN, REAL_POPEN = subprocess.run, subprocess.Popen
seen = []


def check(ok, what):
    if not ok:
        fails.append(what)
        print("FAIL " + what)


def sh(*a, cwd=None):
    return REAL_RUN(a, cwd=cwd, capture_output=True, text=True)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def no_workflow(root):
    """Done line 4's guard for the frozen Touches entry: the workflow file must not exist."""
    return not os.path.exists(os.path.join(root, ".github", "workflows", "wiki-publish.yml"))


STUB = os.path.join(TMP, "gh_stub.py")
put(STUB, 'import os, sys\nif sys.argv[1:3] == ["pr", "list"]:\n    sys.stdout.write("[]")\n    sys.exit(0)\nsys.exit(1)\n')
LAUNCH = os.path.join(TMP, "gh.cmd" if os.name == "nt" else "gh.sh")
put(LAUNCH, ('@"%s" "%s" %%*\r\n' % (sys.executable, STUB)) if os.name == "nt" else '#!/bin/sh\nexec "%s" "%s" "$@"\n' % (sys.executable, STUB))
os.chmod(LAUNCH, 0o755)
put(os.path.join(TMP, "list"), "zzzunrelatedname\n")
os.environ.update(LOOP_GH=LAUNCH, LOOP_PRIVATE_NAMES=os.path.join(TMP, "list"), GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="1",
                  GIT_CONFIG_KEY_0="core.autocrlf", GIT_CONFIG_VALUE_0="false")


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
        put("%s/docs/wiki/spec-%s.md" % (r, n), "<!-- workflow-docs -->\n# Page %s: what\nPrinciple: 1 Guided\n\nThis toy page says what the feature does in more than ten plain words.\n" % n)
    put(r + "/.loop/config.json", '{"wiki_dir": "docs/wiki", "base": "main"}\n')
    put(r + "/.loop/docs.tsv", "# page\tpaths\nHome\tREADME.md\nspec-AAA\tcode.py\nspec-BBB\tcode.py\n")
    put(r + "/README.md", "# toy\n")
    put(r + "/code.py", "print(1)\n")
    put(r + "/docs/wiki/Home.md", "<!-- workflow-docs -->\n# Home\n\nThis is the toy home page and it has more than ten words of plain text.\n\n## System design\n\nIntro.\n")
    put(r + "/.loop/system-map.tsv", "setting\tgh_timeout\t20\nsetting\tscan_timeout\t60\nsystem\tone\tone.svg\tSystem one\tmap\nbox\tone\tspec-AAA\tL\nbox\tone\tspec-BBB\tL\n")
    sysmap.write_home(r)
    sh("git", "add", "-A", cwd=r)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=r)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=r)
    return r


def record(real):
    def run(cmd, *a, **kw):
        seen.append((list(cmd) if not isinstance(cmd, str) else [cmd], kw.get("cwd")))
        return real(cmd, *a, **kw)
    return run


def argv_ok(argv, cwd):
    exe = os.path.basename(str(argv[0])).lower()
    words = " ".join(map(str, argv)).lower()
    if any(w in words.split() or w in exe for w in ("claude", "anthropic", "curl", "codex", "openai")):
        return "a model or network program: %s" % argv[:3]
    if exe.startswith("git"):
        rest, sub = [str(a) for a in argv[1:]], ""
        while rest:
            word = rest.pop(0)
            if word in ("-C", "-c"):
                rest.pop(0)
            elif not word.startswith("-"):
                sub = word
                break
        ok = {"clone", "config", "remote", "rev-parse", "rev-list", "log", "diff", "add", "commit", "push", "status", "fetch", "worktree", "ls-files", "show", "cat-file", "init", "symbolic-ref", "merge-base", "for-each-ref", "diff-tree", "checkout"}
        if sub not in ok:
            return "a git subcommand outside publish's list: %s" % sub
        if sub == "push" and not (cwd and os.path.basename(os.path.dirname(str(cwd))).startswith("wiki-") or "wiki" in str(cwd)):
            return "a push outside the wiki clone (cwd %s)" % cwd
        if sub == "worktree" and "list" not in argv:
            return "git worktree other than list"
        return ""
    if exe.startswith("gh"):
        rest = [str(a) for a in argv[1:]]
        if rest[:2] == ["pr", "list"]:
            return "" if "--state" in rest and rest[rest.index("--state") + 1] == "open" and "--json" in rest else "gh pr list without --state open and --json"
        if rest[:1] == ["api"]:
            bad = [a for a in rest if a in ("-X", "-f", "-F", "--field", "--raw-field", "--input") or a.startswith("--method")]
            return "" if not bad else "gh api writes: %s" % bad
        return "gh %s" % " ".join(rest[:2])
    if exe.startswith("python"):
        return "" if "-c" in argv or str(argv[1]).endswith(".py") else "python"
    return ""


r = fixture()
check(no_workflow(r), "the workflow file exists on the fixture")
os.makedirs(r + "/.github/workflows")
put(r + "/.github/workflows/wiki-publish.yml", "name: x\n")
check(not no_workflow(r), "the guard does not fail on a planted workflow file")
os.remove(r + "/.github/workflows/wiki-publish.yml")

refs = sh("git", "for-each-ref", "--format=%(refname) %(objectname)", cwd=r).stdout
head = sh("git", "rev-parse", "HEAD", cwd=r).stdout
subprocess.run, subprocess.Popen = record(REAL_RUN), record(REAL_POPEN)
import docs  # noqa: E402
import render  # noqa: E402
os.chdir(r)
try:
    render.refresh(r, check=True)
    render.refresh(r)
    sysmap.write_home(r, True)
    sysmap.write_home(r)
    for argv in (["docs.py", "check"], ["docs.py", "publish", "--dry-run"], ["docs.py", "publish"]):
        sys.argv = argv
        try:
            docs.main()
        except SystemExit:
            pass
finally:
    subprocess.run, subprocess.Popen = REAL_RUN, REAL_POPEN
    os.chdir(HERE)
check(len(seen) > 5, "the recorder saw only %d programs" % len(seen))
for argv, cwd in seen:
    why = argv_ok(argv, cwd)
    check(not why, "%s (%s)" % (why, argv[:4]))
check(any(os.path.basename(str(a[0])).lower().startswith("gh") for a, _ in seen), "the marks step never ran gh: the recorder is blind")
check(any("-c" in a for a, _ in seen if os.path.basename(str(a[0])).lower().startswith("python")), "the scan never ran: the recorder is blind")
check(sh("git", "for-each-ref", "--format=%(refname) %(objectname)", cwd=r).stdout == refs and sh("git", "rev-parse", "HEAD", cwd=r).stdout == head, "the fixture's HEAD or refs changed")
check(sh("git", "status", "--porcelain", cwd=r).stdout.strip() == "", "the publish changed main's tree")
check(no_workflow(os.path.abspath(os.path.join(HERE, "..", ".."))), "the real head has .github/workflows/wiki-publish.yml")

print("FAIL" if fails else "PASS", "test-sysmap-noai: %d failures" % len(fails))
sys.exit(1 if fails else 0)
