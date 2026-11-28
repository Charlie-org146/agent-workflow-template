#!/usr/bin/env python3
# windows: ok
"""Resolve an old requirement ID through spec_data.tsv: usage spec-resolve.py ROOT OLD-ID
Exit 0 and print the new IDs when ROOT's spec_data.tsv has an `old` row for OLD-ID (not retired) and every new ID is a live
requirement line ("- **ID** (status) ...", the status word New, Changed, Reviewed, Draft or Edited, then optional tags) on a docs/wiki/spec-*.md page. Exit 1 and print why otherwise. Shared by the toys that
used to read an old page (v110-spec-in-2): test-pods, test-machine."""
import glob
import os
import re
import sys

root, old = sys.argv[1], sys.argv[2]
rows = [l.split("\t") for l in open(os.path.join(root, "skills", "workflow-docs", "scripts", "spec_data.tsv")).read().split("\n")]
hit = [r for r in rows if r[0] == "old" and r[1] == old]
if not hit:
    print("NO ROW: spec_data.tsv has no old row for " + old)
    sys.exit(1)
if hit[0][2] == "retired":
    print("RETIRED: " + old)
    sys.exit(1)
live, stated = set(), set()
for f in glob.glob(os.path.join(root, "docs", "wiki", "spec-*.md")):
    for line in open(f):
        m = re.match(r"^- \*\*([A-Z]{2,5}-\d+(?:\.\d+)?(?:, [A-Z]{2,5}-\d+(?:\.\d+)?)*)\*\*", line)
        if m:
            live.update(m.group(1).split(", "))
            if re.match(r"^- \*\*[^*]*\*\* \((?:New|Changed|Reviewed|Draft|Edited)(?:, [A-Za-z-]+)*\)", line):
                stated.update(m.group(1).split(", "))
want = hit[0][2].split(",")
gone = [i for i in want if i not in live]
if gone:
    print("NOT LIVE: %s resolves to %s, not on a spec page: %s" % (old, ",".join(want), ",".join(gone)))
    sys.exit(1)
bare = [i for i in want if i not in stated]
if bare:
    print("NO STATUS: %s resolves to %s; no status word on the spec line of: %s" % (old, ",".join(want), ",".join(bare)))
    sys.exit(1)
print(",".join(want))
