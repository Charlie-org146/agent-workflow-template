#!/usr/bin/env python3
# windows: skip
# reads: skills/workflow-delivery/scripts/sizing.py skills/workflow-delivery/scripts/sizing_rules.py skills/workflow-regression/scripts/regression.py skills/workflow-regression/scripts/regression_rows.py skills/workflow-release/scripts/autorelease.py skills/workflow-release/scripts/autorelease_gate.py
"""move-only (v110-main-checks-green): three scripts stay under package.py's 20 KB cap because code moved, unchanged, into sibling
modules. Keeps true afterwards: each parent is under the cap with 1 KB of room, every moved name is imported back by its parent, its
body equals the frozen hash (normalized source text), no new module imports its parent, `ids` is in listing.json, and lanes-trace's
own limit is a whole number of seconds at least 1.25 times the seconds in its own note."""
import ast
import hashlib
import json
import math
import os
import re
import sys

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
fails = 0


def check(ok, what):
    global fails
    print("%s: %s" % ("PASS" if ok else "FAIL", what))
    fails += not ok


FROZEN = json.loads(r'''{
 "autorelease": {
  "dir": "skills/workflow-release/scripts",
  "hashes": {
   "RED": "f787d0bdc1f449e4",
   "fail": "5b53e9fc03c73029",
   "local_gap": "59e4ea006cdf6c08",
   "sh": "118b5f967b872de3",
   "status_held": "c1304da8ea45dd03"
  },
  "module": "autorelease_gate"
 },
 "regression": {
  "dir": "skills/workflow-regression/scripts",
  "hashes": {
   "FIELDS": "11702e12ed3aa852",
   "active": "db6aef51ac386de4",
   "cells_of": "df59b688ef379b66",
   "cmd_criteria": "1b87086dbbf2471f",
   "cmd_ids": "6859676f4f03e88b",
   "gaps": "c33e5c9098c4ee46",
   "git": "c9670c78f1dc600f",
   "path_of": "d0912cf5eca07620",
   "read_rows": "cca43c34b3ce75d5",
   "run": "b88d24a2e2c6513f",
   "top": "f5952afe59d163f1"
  },
  "module": "regression_rows"
 },
 "sizing": {
  "dir": "skills/workflow-delivery/scripts",
  "hashes": {
   "ABSENT": "5565d9f837a22c8e",
   "BAD_LEVELS": "d60efb7f2ed445a3",
   "FIXED": "8088a4bb89f40425",
   "FIXED_OK": "e2e959c2211568b3",
   "FORMS": "3ad7b409bdfbf1fd",
   "ORDER": "37bd7e3a6da1a8e4",
   "SIZE_LEVELS": "4b99649b27dd8342",
   "VARIABLE": "1ac3ab39a28cd71d",
   "_f": "55a8047e9199f762",
   "_validate": "fc12b02b88211c66",
   "levels_of": "cfe00eec6bfa2204",
   "validate": "6aefaf2f4ac507a7"
  },
  "module": "sizing_rules"
 }
}''')
cap = 20 * 1024 if re.search(r"MAX_SCRIPT = 200, 5000000, 20 \* 1024|MAX_SCRIPT\s*=\s*20 \* 1024", open(os.path.join(root, "dev", "package.py")).read()) else 0


def nodes(path):
    text = open(path).read()
    tree = ast.parse(text)
    lines = text.split("\n")
    out = {}
    for n in tree.body:
        names = {n.name} if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else {t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)}
        for name in names:
            out[name] = hashlib.sha256("\n".join(l.rstrip() for l in lines[n.lineno - 1:n.end_lineno]).encode()).hexdigest()[:16]
    return tree, out


check(cap == 20480, "package.py's script cap is 20 KB")
for parent, info in sorted(FROZEN.items()):
    folder = os.path.join(root, info["dir"])
    ppath, mpath = os.path.join(folder, parent + ".py"), os.path.join(folder, info["module"] + ".py")
    size = os.path.getsize(ppath)
    check(size < cap - 1024, "%s.py is %d bytes: under the %d cap with 1 KB of room" % (parent, size, cap))
    if not os.path.exists(mpath):
        check(False, "%s.py exists beside %s.py" % (info["module"], parent))
        continue
    ptree, _ = nodes(ppath)
    mtree, mhash = nodes(mpath)
    back = {a.name for n in ptree.body if isinstance(n, ast.ImportFrom) and n.module == info["module"] for a in n.names}
    check(set(info["hashes"]) <= back, "%s imports every moved name back from %s" % (parent, info["module"]))
    check(all(mhash.get(k) == v for k, v in info["hashes"].items()), "every moved body in %s equals its frozen text (%d names)" % (info["module"], len(info["hashes"])))
    imports = {a.name.split(".")[0] for n in ast.walk(mtree) if isinstance(n, ast.Import) for a in n.names} | {n.module.split(".")[0] for n in ast.walk(mtree) if isinstance(n, ast.ImportFrom) and n.module}
    check(parent not in imports, "%s does not import its parent %s" % (info["module"], parent))

listing = json.load(open(os.path.join(root, "listing.json")))
check("ids" in listing.get("commands", []), "listing.json names the regression.py ids command")

limits = [l.rstrip("\n").split("\t") for l in open(os.path.join(root, ".loop", "regression-limits.tsv")) if l.strip() and l[0] != "#"]
row = [l for l in limits if l[0] == "lanes-trace"]
ok = bool(row) and len(row[0]) > 1 and row[0][1].isdigit()
check(ok, "lanes-trace has its own limit, a whole number of seconds (not the word nightly)")
if ok:
    note = row[0][2] if len(row[0]) > 2 else ""
    seen = re.search(r"measured (\d+(?:[.]\d+)?) s", note)
    check(note.startswith("provisional") or (bool(seen) and int(row[0][1]) >= math.ceil(1.25 * float(seen.group(1)))), "its limit is provisional, or at least 1.25 times the seconds in its own note")
approved = open(os.path.join(root, "dev", "toy", "approved-row-changes.tsv")).read().split("\n")
check("limit:lanes-trace" in [l.split("\t")[0] for l in approved], "approved-row-changes.tsv has the limit:lanes-trace line")

print("%d failed" % fails)
sys.exit(1 if fails else 0)
