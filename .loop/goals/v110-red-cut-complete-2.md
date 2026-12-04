# A runner's PR shard and tree job stop waiting on memory, so cut-complete passes within its row limit (#6045)

- Slug: v110-red-cut-complete-2
- Review: one
- Touches: skills/workflow-regression/scripts/regression.py, .loop/regression.tsv, .loop/regression-relevel.tsv
- ETA: 345 active minutes (estimate 274m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a PR shard on a runner (LOOP_PR_SHARD set, with or without --ids) or the PR tree job (--tree with GITHUB_ACTIONS=true, the marker GitHub sets on every runner and automation.py already reads), when regression.py run starts it, then it does not call the memory wait (regression.py around line 259). A heavy run on a machine, a --tree run included (no GITHUB_ACTIONS), still waits on memory as it does now.
2. A new land row, category defect, link https://github.com/Charlie-org146/agent-workflow-template/issues/6045, runs `LOOP_TOY_ONLY=over-budget timeout 120 python3 dev/toy/test-cut-complete.py` with no forced free-memory value, and requires both the toy's exit status 0 and one over-budget PASS line; its description names #6096. On a machine without GNU timeout it is skipped, not failed. It is seen red on GitHub at a head that has the row and not the fix, and green at the fix head.
3. The row cut-complete passes within its current row limit on a dispatch of regression.yml at the fix head (target cut-complete). After merge, cut-complete on main's next scheduled run is green; if it is not, #6045 is reopened.
4. Per-row times of a PR run at the fix head are compared with PR run 47155325032 from the same t.tsv artifacts, and the rows whose time drops are named in the PR notes. For the rows both runs ran, the fix head's total row time is lower than run 47155325032's total for the same rows.
5. dev/toy/test-cut-complete.py, row limits, levels, and existing tests and rows stay as they are.

## In this goal
- The regression.py change for a runner's PR shard and tree job, the new defect row and its levels line.

## Not in this goal
- Any edit to dev/toy/test-cut-complete.py, memline.py or row limits; the memory wait for machine runs; any other change to tests, rows or known reds.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
