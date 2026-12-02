# Plan: v110-r3-seen-red (revision 1)

Files: .loop/regression.tsv
Lines: 2
Gates: none
Classes: none

## Steps
1. In this worktree, run `python3 skills/workflow-regression/scripts/regression.py red r3-task-files --break "<one command that makes task_record.covers return none in the copy>"`, dry (no --live), with the store variable unset. The break is applied to the tool's copy of HEAD, never to this worktree.
2. The tool writes the seen_red date of row r3-task-files and nothing else; check `git diff` is one field of one row.
3. Send the one-line row diff to the operation before the commit; quote the tool's output in `## PR notes`.
4. Fill `## Verify by hand` (the row's seen_red field is a date; regression.py unproven no longer lists r3-task-files).
Not in this goal: any other row, any toy, any code, any hand edit of the tsv.
