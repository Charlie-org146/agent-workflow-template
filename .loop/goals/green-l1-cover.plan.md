# green-l1-cover: plan

Files: dev/toy/test-l1.py, dev/toy/test-cover-lane.sh, dev/toy/regression-pr-every-row.fixture.txt
Lines: 120
Gates: the full GitHub run at the head, console rule-7 record on the toy diff
Classes: none

Goal: the rows cover-lane, lvl-l1-cover and lvl-table-refused (and lvl-l1-select's timeout) pass on a full GitHub run of this goal's head, each seen red first on today's main. lvl-l1-pin is met as already green (main runs 46680039804 and 46665370505) and cover-claim is met by one named local full pass at the goal's head (owner ruling C1068); neither row is touched. No row is loosened, deleted, waived, moved to a later level or given a longer limit. Only toy files change.

## Causes found (read-only, isolated clone with its own HOME)

1. lvl-l1-cover and lvl-table-refused: `dev/toy/test-l1.py` writes a stand-in workflow text (`OURS`, line 23) that hashes to none of the five reviewed texts in `cover.py` `WF_SHA`, so the cover reports WF and runs local. The committed `.github/workflows/regression-pr.yml` is the reviewed fifth text (sha1 0aae2127...).
2. cover-lane: `dev/toy/test-cover-lane.sh` copies a pasted older every-row text (`dev/toy/regression-pr-every-row.fixture.txt`, WF_SHA[3]). Its first variant edit (line 92) looks for text that copy lacks, the assert aborts, the toy is left on main, and the next `unwf` reverts the workflow commit, so later cases cascade.
3. lvl-l1-select: locally the toy's inner `regression.py run` waits in the memory gate (memline.wait_memory) on the GB floor (`min_free_memory_gb` 3), not the 25% start line (LOOP_FREE_PCT=100 still hangs; LOOP_FREE_GB=100 finishes, 14 PASS). The GitHub cause of its 900 s timeout is UNPROVEN: it showed the inner `regression.py run L1` in a nanosleep, consistent with this site, but nothing here reproduces it on a runner. Setting the floor to 0 follows test-cover-lane.sh, test-cover.sh and test-criteria.sh; it counts as fixed only when the full GitHub run at the head shows the row inside its limit.

## Build steps, in order (toy files only, all uncommitted until the console's rule-7 record on one exact diff)

1. `dev/toy/test-l1.py`: the fixture writes the committed workflow text (read at run time, no pasted copy) instead of `OURS`; the fixture config sets `min_free_memory_gb` 0. `dev/toy/lvl_fixture.py` is not in Touches; if the config must go there, ask operation-mac first.
2. `dev/toy/test-cover-lane.sh`: copy the committed workflow text at run time; the variant edits target text the committed file has (shard timeout-minutes 45, not 30); a failed variant edit aborts cleanly with a FAIL line and never leaves the toy on main or reverts the workflow.
3. The committed text is the reached-row text, so the cover mode moves from "every" to "reached" and needs an armed table (a `lvl-armed` row plus a levels record with L1 entries). Each assert that moves keeps its old strength as an exact expected value in the new mode, never a looser substring or >=; an "every"-mode behaviour still worth covering is kept as an additive case.
4. `dev/toy/regression-pr-every-row.fixture.txt`: removed or left unused (a test change, in the same diff), per operation-mac.
5. Send operation-mac one diff of all toy changes with the list of moved asserts (old to new values) before any commit.

## Tests (each seen red first on today's main)

The existing rows: `python3 dev/toy/test-l1.py cover`, `python3 dev/toy/test-l1.py select`, `bash dev/toy/ci-env.sh bash dev/toy/test-cover-lane.sh`, and the row lvl-table-refused's command. Red on main is the GitHub runs above (46680039804, 46665370505) and the same failures reproduced in /private/tmp/gl1c. Green is claimed only from the full GitHub run at the head, naming the command.

## What could break

The toys read from the committed workflow, so any later reviewed change to `regression-pr.yml` changes what they exercise (intended). The cover mode change in cover-lane may move many asserts; each is kept at its old strength. lvl-l1-select may still time out on GitHub if the memory gate is not its cause.

## Out of scope

lvl-l1-pin and cover-claim (met by ruling C1068), any change to cover.py, completion.py, regression-pr.yml or any row line, limit, level or shard budget.

PENDING: none
