#!/usr/bin/env python3
# windows: ok
"""Home's "Requirements by feature" has a heading for every principle and, under each, a heading for every spec page that
spec_data.tsv's page rows give that principle, derived from the data (v110-spec-in-2; replaces the topic-heading check,
since this repo's topics setting no longer shapes Home). usage: home-by-principle.py [ROOT]. Exit 0 and print OK, or exit 1 and list what is missing."""
import re
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "."
rows = [l.split("\t") for l in open(root + "/skills/workflow-docs/scripts/spec_data.tsv").read().split("\n") if l.startswith("page\t")]
home = open(root + "/docs/wiki/Home.md").read()
if "\n## Requirements by feature" not in home:
    sys.exit("FAIL: Home has no Requirements by feature section")
sec = home[home.index("\n## Requirements by feature"):]
got = {}
for part in re.split(r"\n(?=### Principle )", sec)[1:]:
    m = re.match(r"### Principle (\d+) (.*)", part)
    got[m.group(1)] = (m.group(2), re.findall(r"^#### (.*)$", part, re.M))
want, names, bad = {}, {}, []
for r in rows:
    t = open(root + "/docs/wiki/" + r[1]).read().split("\n")
    pr = [x for x in t if x.startswith("Principle: ")][0].split(" ", 2)
    if pr[1] != r[2]:
        bad.append("%s says principle %s, spec_data.tsv says %s" % (r[1], pr[1], r[2]))
    want.setdefault(pr[1], []).append(t[0][2:].split(":")[0])
    names[pr[1]] = pr[2]
for n, titles in sorted(want.items()):
    if n not in got:
        bad.append("Home has no heading for principle " + n)
        continue
    if got[n][0] != names[n]:
        bad.append("principle %s heading says %r, the spec page says %r" % (n, got[n][0], names[n]))
    bad += ["principle %s has no #### %s" % (n, ti) for ti in titles if ti not in got[n][1]]
if bad:
    print("FAIL: " + "; ".join(bad))
    sys.exit(1)
print("OK: %d principles, %d spec pages" % (len(got), len(rows)))
