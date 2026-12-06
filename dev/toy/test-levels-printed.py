#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-regression/scripts/levels.py skills/workflow-regression/scripts/levels_write.py .loop/regression.tsv .loop/regression-relevel.tsv
"""levels-printed-unchanged: marking the rows that fail the printed-lines check changes nothing else in the levels table.

Read the real table and record, mark the failing rows (state printed), write the record text again and read it back. Every entry keeps
every cell but state (so each row's command hash is unchanged), no row is added or lost, the validation problems are the same set, and
only rows whose command fails the check carry the state printed."""
import os
import sys

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-regression", "scripts"))
import levels  # noqa: E402
import levels_write as lw  # noqa: E402

before = levels.State(root)
was = {k: dict(e) for k, e in before.entries().items()}
problems = sorted(p.key() for p in levels.validate(before))
marked = lw.mark_printed(before)
text = lw.record_text(before)
after = levels.State(root, levels.text_of(root, levels.TABLE), text, before.risk_text)
now = after.entries()
bad = []
if set(now) != set(was):
    bad.append("the entries differ: %d before, %d after" % (len(was), len(now)))
for key in set(now) & set(was):
    for col in levels.COLS:
        if col != "state" and now[key][col] != was[key][col]:
            bad.append("%s: %s changed" % (key, col))
    row = after.by_id.get(key)
    if row and now[key]["state"] == "printed" and not lw.printed_bad(row["command"]):
        bad.append("%s is printed but its command passes" % key)
    if row and now[key]["state"] != "printed" and now[key]["state"] != "draft" and lw.printed_bad(row["command"]):
        bad.append("%s fails the check and is not printed" % key)
if sorted(p.key() for p in levels.validate(after)) != problems:
    bad.append("the validation problems changed")
for line in bad[:20]:
    print("FAIL " + line)
if bad:
    sys.exit(1)
print("PASS: %d entries, %d marked printed, every other cell and the validation unchanged" % (len(now), sum(1 for e in now.values() if e["state"] == "printed")))
