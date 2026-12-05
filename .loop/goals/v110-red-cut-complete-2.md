# A runner's PR shard and tree job stop waiting on memory, so cut-complete passes within its row limit (#6045)

- Slug: v110-red-cut-complete-2
- Review: one
- Touches: skills/workflow-regression/scripts/regression.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv
- Searched (C2249, C2328): in this repo, the memory wait regression.py calls (regression.py:260-261, lanes_cli.wait_memory at lanes_cli.py:392, into memline.wait_memory at memline.py:216) and the runner checks already in use (automation.py:224 and dev/toy/matrix-smoke.py:187 read GITHUB_ACTIONS; rules.py:254 reads CI or GITHUB_ACTIONS). Upstream: GitHub's Actions variables reference (GITHUB_ACTIONS is always "true" while GitHub Actions runs the workflow; RUNNER_ENVIRONMENT tells github-hosted from self-hosted), and the CI-detection packages ci-info (PyPI, a port of watson/ci-info) and ci.py.
- Adopts: GitHub's own GITHUB_ACTIONS=true marker, read the way automation.py:224 already reads it, and the existing memline wait, unchanged for machine runs. No package: ci-info and ci.py answer "is this any CI", which is broader than this check needs, and would add a dependency for one variable read.
- Touches added (C2341, goal.py touches by operation-mac): .loop/regression-red.tsv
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

## Classes

- a tool change in regression.py's memory check, limited to a runner's PR shard and tree job; a new test row (defect, #6045) and its line in .loop/regression-relevel.tsv; one extra push and two dispatches (red head, fix head), each on top's GO. The PR says "Fixes #6045", and "Fixes #6096" only if the fix head's total row time is lower (Rule 1) (https://github.com/Charlie-org146/agent-workflow-template/issues/6096, C2299). The per-row time compare's baseline is PR run 47155325032 (regression-pr, head aa5befa74dbe): the console measured 864 rows and 145.5 min of row time, 37 rows over 60 s taking 54% of it, many at 197 to 202 s (C2306).

## Rules every step keeps

- Seen-red step (C2296), each push and dispatch on operation-top's GO: (1) one extra push of a red head (the new row, without the fix) to this goal's own branch; (2) one dispatch of regression.yml on that branch with target set to the new row's id only; (3) `regression.py red <id> --off-platform --runner linux-ci --commit <red sha>`; (4) then the fix push. The PR notes name every extra push and dispatch.
- Rule 1: the new row's category is defect and its link is the full https issue URL; the PR body says "Fixes #6045" and "Fixes #6096" (one change fixes both; top 21:47). The new row links #6045, the red it proves; the per-row time compare is #6096's proof. If the fix head's total row time is not lower, the PR does not say "Fixes #6096".
- Rule 2: the new row requires the toy's exit status 0 as well as its printed line: the output is captured first (`out=$(...) && printf '%s\n' "$out" | grep -q ...`), never only `| tail -1 | grep`.
- Rule 3: every Touches line is in the committed goal file before the first push.
- Proof is GitHub's checks at the exact head, and the two dispatches above: the seen-red one and the fix-head one (target cut-complete), each on operation-top's GO at build time. Nothing runs locally (C2268).
- ETA history for the plan's step ETAs: a regression.yml dispatch took 20 to 24 min (11 of the last 12 dispatches, 2026-11-23); a regression-pr run took 24 to 27 min (52 min at most, last 12 runs).

## PR notes (the worker writes and commits this section in the goal file before the fix push)

- First line: Fixes #6045 (https://github.com/Charlie-org146/agent-workflow-template/issues/6045). Also: Fixes #6096 (https://github.com/Charlie-org146/agent-workflow-template/issues/6096), only if the fix head's total row time is lower than run 47155325032's for the same rows.
- The red head's sha, its extra push and its dispatch run id; the regression.py red record line; the fix head's sha.
- The test and row changes by name, for the console's rule-7 record (see Classes).
- The rows not run here (route A): the not-run-here list read from regression.yml and the PR's checks at the fix head.
- The board.py note line, and any refusal line from the tool, word for word.
- Gap list (C2329): the PR body carries a "## Gap list" section before any merge ask. It lists every gap between the diff and the pages the change touches, or says "No gaps". A safety or privacy gap stops the merge and goes to operation-top at once.

## Verify by hand

1. Read regression.py's memory-check line at the fix head. Expect: a runner's PR shard or tree run skips the memory wait; a machine run does not.
2. Open the dispatch run the PR notes name for the red head. Expect: the new row failed.
3. Open the dispatch run for the fix head with target cut-complete. Expect: cut-complete passed within its row limit.
4. After merge, open main's next scheduled regression run. Expect: cut-complete is green.
