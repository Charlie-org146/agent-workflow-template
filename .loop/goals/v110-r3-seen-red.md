# Record r3-task-files' seen_red date through the tool

- Slug: v110-r3-seen-red
- Review: one
- Touches: .loop/regression.tsv
- ETA: 270 active minutes (estimate 213m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. .loop/regression.tsv's row r3-task-files gets its seen_red date through regression.py red only, the tool writing it. No other field or row changes.
2. The red proof re-runs in this goal's own worktree, dry, no store env (env -u), with the same break (task_record.covers returns none), and its output is quoted in the PR notes.
3. The docs and test checks pass, and existing tests and rows stay as they are, apart from that one tool-written field.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
