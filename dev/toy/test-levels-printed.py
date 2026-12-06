#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-regression/scripts/levels.py skills/workflow-regression/scripts/levels_write.py .loop/regression.tsv .loop/regression-relevel.tsv
"""levels-printed-unchanged: the printed-lines check leaves the levels table as it was.

Read the real table and record, write the record text again with the writer and read it back. Every entry keeps every cell (so each
row's level and command hash are unchanged), no row is added or lost, no entry carries a state but blank or draft, and the
validation problems are the same set."""
import os
import sys

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-regression", "scripts"))
import levels  # noqa: E402
import levels_write as lw  # noqa: E402

before = levels.State(root)
was = {k: dict(e) for k, e in before.entries().items()}
problems = sorted(p.key() for p in levels.validate(before))
text = lw.record_text(before)
after = levels.State(root, levels.text_of(root, levels.TABLE), text, before.risk_text)
now = after.entries()
bad = []
if set(now) != set(was):
    bad.append("the entries differ: %d before, %d after" % (len(was), len(now)))
for key in set(now) & set(was):
    for col in levels.COLS:
        if now[key][col] != was[key][col]:
            bad.append("%s: %s changed" % (key, col))
    if now[key]["state"] not in ("", "draft"):
        bad.append("%s carries the state %r" % (key, now[key]["state"]))
if sorted(p.key() for p in levels.validate(after)) != problems:
    bad.append("the validation problems changed")
for line in bad[:20]:
    print("FAIL " + line)
if bad:
    sys.exit(1)
print("PASS: %d entries, every cell, the states and the validation unchanged" % len(now))
