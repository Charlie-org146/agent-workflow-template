#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-docs/scripts/deployments.py skills/workflow-docs/scripts/pageformat.py
"""A repo with a `topics` setting gets its Home feature table regrouped by topic (deployments.regroup and topics_of), on a throwaway
repo. This repo's own topics setting no longer shapes Home (v110-spec-in-2), so the regroup is proven here, for adopters.
usage: test-home-topics.py [SCRIPTS_DIR]   SCRIPTS_DIR defaults to skills/workflow-docs/scripts next to this repo."""
import json
import os
import sys
import tempfile

scripts = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "workflow-docs", "scripts")
sys.path.insert(0, scripts)
import deployments  # noqa: E402

bad = 0


def check(ok, text):
    global bad
    print(("PASS: " if ok else "FAIL: ") + text)
    bad += not ok


def row(n):
    return "| [%s](%s) | does %s | use %s | m-%s |" % (n, n, n.lower(), n.lower(), n.lower())


HOME = ("# Home\n\n| Feature | What it does | How to use | Milestone |\n|---|---|---|---|\n"
        + "\n".join(row(n) for n in ("Zulu", "Echo", "Yankee", "Alpha", "Xray", "Delta")) + "\n\nafter\n")
# config order is Quality before Build (not alphabetical); Build holds two pages listed out of alphabetical order; Yankee and Xray are unlisted
CONFIG = {"topics": {"Quality": ["Zulu"], "Build": ["Echo", "Alpha", "Delta"]}}
WANT = [("Quality", "Zulu"), ("Build", "Alpha"), ("Build", "Delta"), ("Build", "Echo"), ("Other", "Xray"), ("Other", "Yankee")]
with tempfile.TemporaryDirectory() as repo:
    os.makedirs(os.path.join(repo, ".loop"))
    json.dump(CONFIG, open(os.path.join(repo, ".loop", "config.json"), "w"))
    topics = deployments.topics_of(repo)
    check(topics == CONFIG["topics"] and list(topics) == ["Quality", "Build"], "topics_of reads the topics setting, in its order: %s" % topics)
    out = deployments.regroup(HOME, topics)
    rows = [l for l in out.split("\n") if l.startswith("| ") and "---" not in l]
    check(rows and rows[0].startswith("| Topic |"), "the regrouped table has a Topic column first")
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows[1:]]
    got = [(c[0], c[1].split("]")[0].lstrip("[")) for c in cells]
    check(got == WANT, "rows follow the setting's topic order (not alphabetical), pages sorted by name inside a topic, unlisted pages last as Other: %s" % got)
    check(all(c[2:] == ["does %s" % n.lower(), "use %s" % n.lower(), "m-%s" % n.lower()] for c, (_, n) in zip(cells, got)), "every row, the Other ones too, keeps its other columns")
    check(out.endswith("after\n") and out.startswith("# Home"), "the text around the table is untouched")
    check(deployments.regroup(out, topics) == out, "a table that already has the Topic column (5-cell rows) is regrouped to itself")
with tempfile.TemporaryDirectory() as repo:
    check(deployments.topics_of(repo) == {} and deployments.regroup(HOME, {}) == HOME, "with no topics setting Home is left as it is")
print("ALL PASS" if not bad else "%d FAILED" % bad)
sys.exit(1 if bad else 0)
