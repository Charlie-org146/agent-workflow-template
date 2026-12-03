#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-docs/scripts/docs.py skills/workflow-docs/scripts/spec.py skills/workflow-release/scripts/release.py .loop/routines.tsv
"""wiki-publish-quiet: docs.py publish applies the same spec.quiet docs.py check applies, so the routines.tsv FORMAT lines for routines on
pointer pages no longer refuse a publish, while release.docs_trouble (the cut gate's and the reviewer's call) still reports them and a routine
on a page that is not a pointer page still refuses publish.
Builds a throwaway repo from a copy of this repo's tracked files (no network: its origin is a local bare path, a fake gh first on PATH, an
explicit minimal env built from scratch with nothing from the caller, TD3581). PASS lines print after their asserts; FAIL on a miss;
"ALL PASS" last. Made-up names only."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
tmp = tempfile.mkdtemp(prefix="wiki-publish-quiet-")
home = os.path.join(tmp, "home")
bindir = os.path.join(tmp, "bin")
repo = os.path.join(tmp, "repo")
for d in (home, bindir, repo):
    os.makedirs(d)
with open(os.path.join(bindir, "gh"), "w", newline="\n") as handle:
    handle.write("#!/bin/sh\nexit 1\n")
os.chmod(os.path.join(bindir, "gh"), 0o755)
system_path = os.environ.get("PATH", "")
env = {"PATH": bindir + os.pathsep + system_path, "HOME": home, "USERPROFILE": home, "LANG": "C", "LOOP_ROLE": "worker",
       "GIT_TERMINAL_PROMPT": "0", "GH_PROMPT_DISABLED": "1"}
if os.environ.get("SYSTEMROOT"):
    env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]  # Windows needs it to start a process
os.environ.clear()  # an explicit, minimal environment: nothing from the caller reaches the fixture
os.environ.update(env)
fails = 0


def check(name, ok):
    global fails
    print(("PASS: " if ok else "FAIL: ") + name)
    fails += 0 if ok else 1


def git(*args, cwd=None):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"] + list(args),
                          cwd=cwd or repo, capture_output=True, text=True)


names = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True).stdout.split("\0")
for name in names:
    src = os.path.join(root, name)
    if name and os.path.isfile(src):
        dst = os.path.join(repo, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
for name in ("skills/workflow-docs/scripts/docs.py", "skills/workflow-docs/scripts/spec.py", "skills/workflow-release/scripts/release.py"):
    shutil.copy2(os.path.join(root, name), os.path.join(repo, name))  # the code under test, even when uncommitted
git("init", "-q", "-b", "main")
git("add", "-A")
git("commit", "-q", "-m", "fixture")
bare = os.path.join(tmp, "madeup.wiki.git")  # the local wiki origin docs.py publish clones: no network
git("init", "-q", "--bare", bare, cwd=tmp)
git("remote", "add", "origin", os.path.join(tmp, "madeup"))
docs = os.path.join(repo, "skills", "workflow-docs", "scripts", "docs.py")
ROUTINES = re.compile(r"^FORMAT routines\.tsv:\d+: ")


def publish():
    done = subprocess.run([sys.executable, docs, "publish", "--dry-run"], cwd=repo, capture_output=True, text=True, env=os.environ.copy())
    return (done.stdout + done.stderr).splitlines()


def routine_lines(lines):
    return [l for l in lines if ROUTINES.match(l)]


sys.path.insert(0, os.path.join(repo, "skills", "workflow-release", "scripts"))
sys.path.insert(0, os.path.join(repo, "skills", "workflow-docs", "scripts"))
import release  # noqa: E402

release.DOCS = docs
raw = release.docs_trouble(repo, "HEAD", whole=True)
held = [l for l in raw if re.match(r"^REWRITE routines\.tsv:\d+: FORMAT ", l)]
check("the fixture holds the two routines.tsv DOC-16 FORMAT lines before the publish" if len(held) == 2
      else "the fixture has no routines.tsv DOC-16 line (the case would pass vacuously)", len(held) == 2)
out = publish()
check("docs.py publish no longer reports a routines.tsv FORMAT line for a routine on a pointer page" if not routine_lines(out)
      else "docs.py publish still reports a routines.tsv DOC-16 line for a pointer-page routine", not routine_lines(out))
check("docs.py publish is not refused by the pages-above check" if not any("REFUSED: fix the pages above first." in l for l in out)
      else "docs.py publish is refused: fix the pages above first", not any("REFUSED: fix the pages above first." in l for l in out))
again = [l for l in release.docs_trouble(repo, "HEAD", whole=True) if re.match(r"^REWRITE routines\.tsv:\d+: FORMAT ", l)]
check("release.docs_trouble (the cut gate's and the reviewer's call) still reports the two routines.tsv lines" if len(again) == 2
      else "release.docs_trouble no longer reports them (the cut gate would stop refusing)", len(again) == 2)
path = os.path.join(repo, ".loop", "routines.tsv")
with open(path, "a", newline="\n") as handle:
    handle.write("made-up-round\tMadeUpPage\n")  # a routine on a page that is not a pointer page
out2 = publish()
refused = any("made-up-round" in l for l in out2) and any("REFUSED: fix the pages above first." in l for l in out2)
check("a routine not on a pointer page still refuses publish (named, and the pages-above refusal printed)" if refused
      else "a routine on a non-pointer page was quieted at publish (or the pages-above refusal is missing)", refused)
shutil.rmtree(tmp, ignore_errors=True)
print("ALL PASS" if not fails else "%d FAILED" % fails)
sys.exit(1 if fails else 0)
