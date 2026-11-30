#!/usr/bin/env python3
# reads: skills/workflow-delivery/scripts/sizing.py skills/workflow-delivery/scripts/fit.py skills/workflow-docs/scripts/criteria.py
"""v110-tool-gaps: file names are not words for the sizing classes. No network, no model."""
import os
import sys

here = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(here, "skills", "workflow-delivery", "scripts"))
os.environ["LOOP_ROLE"] = "worker"
import sizing  # noqa: E402

fails = 0


def check(name, ok):
    global fails
    print(("PASS: " if ok else "FAIL: ") + name)
    fails += not ok


got = {"files": ["dev/toy/test-sysmap-publish.py"], "gates": [], "classes": ""}
check("a file name holding publish is not destructive", "destructive" not in sizing.classes_of({}, sizing.text_of(got), got["files"]))
got2 = {"files": ["a.py"], "gates": [], "classes": "delete the user's files"}
check("a destructive Classes line still is", "destructive" in sizing.classes_of({}, sizing.text_of(got2), got2["files"]))
check("a risky path still counts", any("risky path" in h for h in sizing.classes_of({"risky_paths": ["publish"]}, sizing.text_of(got), got["files"])))

# C362: criteria.py revise and add on a spec page, in a throwaway repo with its own HOME
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402

tmp = tempfile.mkdtemp()
env = dict(os.environ, HOME=tmp, GIT_CONFIG_GLOBAL=os.path.join(tmp, "gc"), GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e.test", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e.test")
repo = os.path.join(tmp, "repo")
os.makedirs(os.path.join(repo, "docs", "wiki"))
os.makedirs(os.path.join(repo, ".loop"))
shutil.copy(os.path.join(here, "docs", "wiki", "spec-ADOPT.md"), os.path.join(repo, "docs", "wiki"))
json.dump({"base": "main"}, open(os.path.join(repo, ".loop", "config.json"), "w"))
run = lambda *a: subprocess.run(a, cwd=repo, env=env, capture_output=True, text=True)
run("git", "init", "-q", "-b", "loop/toy")
run("git", "add", "-A")
run("git", "commit", "-qm", "x")
log = os.path.join(repo, ".git", "loop")
os.makedirs(log)
words = json.dumps("revise the adopt spec")
open(os.path.join(log, "owner-words.tsv"), "w").write("o1\t2026-11-30\towner\t%s\ttoy,ADOPT-1,ADOPT-9,spec-ADOPT\n" % words)
crit = os.path.join(here, "skills", "workflow-docs", "scripts", "criteria.py")
r = run("python3", "-B", crit, "revise", "ADOPT-1", "--owner-record", "o1", "--why", "w", "--text", "Any repo adopts with one command.")
page = open(os.path.join(repo, "docs", "wiki", "spec-ADOPT.md")).read()
check("revise works on a spec page", r.returncode == 0 and "- **ADOPT-1** (New) Any repo adopts with one command." in page)
r = run("python3", "-B", crit, "revise", "ADOPT-1", "--owner-record", "o9", "--why", "w", "--text", "Other.")
check("revise without a record naming it is refused", r.returncode != 0)
r = run("python3", "-B", crit, "add", "ADOPT-9", "--owner-record", "o1", "--page", "ADOPT", "--text", "A new row.")
page = open(os.path.join(repo, "docs", "wiki", "spec-ADOPT.md")).read()
check("add puts a new row after the last functional one", r.returncode == 0 and page.index("**ADOPT-9**") > page.index("**ADOPT-3**") and page.index("**ADOPT-9**") < page.index("### Non-functional"))
r = run("python3", "-B", crit, "add", "ADOPT-3", "--owner-record", "o1", "--page", "ADOPT", "--text", "dup")
check("add refuses an ID that exists", r.returncode != 0)
open(os.path.join(repo, "docs", "wiki", "Old.md"), "w").write("- DOC-77: **Unreviewed** an old-shape row\n")
r = run("python3", "-B", crit, "add", "DOC-77", "--owner-record", "o1", "--page", "ADOPT", "--text", "dup")
check("add refuses an ID that exists on an old-shape page", r.returncode != 0)
r = run("python3", "-B", crit, "add", "DEL-9", "--owner-record", "o1", "--page", "ADOPT", "--text", "wrong page")
check("add refuses an ID whose prefix does not belong on the page", r.returncode != 0 and "IDS-PAGE" in r.stdout + r.stderr)
open(os.path.join(tmp, "t.txt"), "w").write("Text file row.\n- a sub bullet\n")
r = run("python3", "-B", crit, "revise", "ADOPT-2", "--owner-record", "o1", "--why", "w", "--text-file", os.path.join(tmp, "t.txt"))
page = open(os.path.join(repo, "docs", "wiki", "spec-ADOPT.md")).read()
check("revise takes --text-file with sub-bullets", r.returncode == 0 and "- **ADOPT-2** (New) Text file row.\n  - a sub bullet\n- **ADOPT-3**" in page)
shutil.rmtree(tmp, ignore_errors=True)

# TD2939: docs.py check names a stale Confidence figure (this repo's pages, the main run stubbed so nothing is fetched)
sys.path.insert(0, os.path.join(here, "skills", "workflow-docs", "scripts"))
import render  # noqa: E402
import sections  # noqa: E402

top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True).stdout.strip()
os.chdir(top)
sections.FULL.clear()
sections.latest_full = lambda slug, ids: {}  # a run that measured nothing: every figure reads "not measured"
os.environ["DOCS_FIGURES"] = "1"
named = render.stale_blocks(top)
check("a stale figure is named with its requirement ID", any(x[1].startswith("Confidence figure ") and "DEL-19" in x[1] for x in named))
sections.FULL.clear()
sections.latest_full = lambda slug, ids: None  # no run to read: figures are kept, nothing is called stale, and the check says so
got = render.stale_blocks(top)
check("with no main run to read, no figure is called stale and a NOTE says so", not any(x[0] == "STALE" and x[1].startswith("Confidence figure") for x in got) and any(x[0] == "NOTE" and "could not read main's run" in x[2] for x in got))
del os.environ["DOCS_FIGURES"]
sections.FULL.clear()
sections.latest_full = lambda slug, ids: 1 / 0  # by default the check makes no read of main's run at all
got = render.stale_blocks(top)
check("by default docs check reads no run and prints the NOTE line", any(x[0] == "NOTE" and "figures not checked" in x[2] for x in got) and not any(x[0] == "STALE" and x[1].startswith("Confidence") for x in got))
sys.exit(1 if fails else 0)
