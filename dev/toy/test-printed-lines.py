#!/usr/bin/env python3
# windows: ok
# reads: skills/workflow-regression/scripts/levels.py skills/workflow-regression/scripts/levels_write.py skills/workflow-regression/scripts/regression.py .loop/regression.tsv
"""printed-lines-need-exit: a row that checks a toy's printed lines must also require the toy's exit status (the owner's rule 2).

Each false-negative shape is refused (PRINTED_LINES_NO_EXIT): a pipe into grep, into tail then grep, with 2>&1 then grep -q, an awk or
sed pipe, and a here-string. Each accepted form passes: the captured `out=$(...) && ...`, the `; rc=$?` capture, `set -o pipefail`,
and a command that reads no printed lines. printed_gate exits with the refusal for a refused shape and for no accepted one."""
import os
import sys

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(root, "skills", "workflow-regression", "scripts"))
import levels_write as lw  # noqa: E402

REFUSED = {
    "pipe into grep": "bash dev/toy/test-x.sh | grep -q PASS",
    "pipe into tail then grep": "bash dev/toy/test-x.sh | tail -1 | grep -q PASS",
    "2>&1 then grep -q": "bash dev/toy/test-x.sh 2>&1 | grep -q PASS",
    "pipe into awk": "bash dev/toy/test-x.sh | awk '/PASS/{f=1} END{exit !f}'",
    "pipe into sed": "bash dev/toy/test-x.sh | sed -n 1p | grep -q PASS",
    "here-string": 'grep -q PASS <<< "$(bash dev/toy/test-x.sh)"',
    "captured with no status": 'out=$(bash dev/toy/test-x.sh 2>&1); echo "$out" | grep -q PASS',
}
ACCEPTED = {
    "captured with &&": 'out=$(bash dev/toy/test-x.sh 2>&1) && printf \'%s\n\' "$out" | grep -q PASS',
    "captured with rc": 'out=$(bash dev/toy/test-x.sh 2>&1); rc=$?; [ $rc -eq 0 ] && echo "$out" | grep -q PASS',
    "pipefail": "set -o pipefail; bash dev/toy/test-x.sh | grep -q PASS",
    "no printed lines": "bash dev/toy/test-x.sh",
    "a pipe that is not a toy": "git log | grep -q fix",
}
bad = []
for name, command in REFUSED.items():
    if not lw.printed_bad(command):
        bad.append("not refused: " + name)
    try:
        lw.printed_gate(root, "no-such-row-xyz", command)
        bad.append("printed_gate did not exit: " + name)
    except SystemExit as stop:
        if "PRINTED_LINES_NO_EXIT" not in str(stop):
            bad.append("printed_gate refusal lacks PRINTED_LINES_NO_EXIT: " + name)
for name, command in ACCEPTED.items():
    if lw.printed_bad(command):
        bad.append("wrongly refused: " + name)
    try:
        lw.printed_gate(root, "no-such-row-xyz", command)
    except SystemExit:
        bad.append("printed_gate exited on an accepted form: " + name)
import levels  # noqa: E402

old = levels.State(root).by_id.get("frozen-done-lines")
if not old or not lw.printed_bad(old["command"]):
    bad.append("the pre-existing row frozen-done-lines is not a row that fails the check")
else:
    try:
        lw.printed_gate(root, "frozen-done-lines", old["command"])  # unchanged: exempt
    except SystemExit:
        bad.append("an unchanged pre-existing row was refused")
    try:
        lw.printed_gate(root, "frozen-done-lines", old["command"] + " # changed")
        bad.append("a changed pre-existing row was not refused")
    except SystemExit as stop:
        if "PRINTED_LINES_NO_EXIT" not in str(stop):
            bad.append("the changed-row refusal lacks PRINTED_LINES_NO_EXIT")
for line in bad:
    print("FAIL " + line)
if bad:
    sys.exit(1)
print("PASS: %d shapes refused, %d forms accepted" % (len(REFUSED), len(ACCEPTED)))
