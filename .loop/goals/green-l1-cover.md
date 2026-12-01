# Make the L1 cover and level rows pass on main: cover-lane, cover-claim, lvl-l1-cover, lvl-l1-select, lvl-l1-pin and lvl-table-refused

- Slug: green-l1-cover
- Review: one
- Task: 28
- Touches: dev/toy/test-l1.py, dev/toy/test-cover-lane.sh, dev/toy/regression-pr-every-row.fixture.txt, dev/toy/test-lvl-table.py, skills/workflow-delivery/scripts/cover_claims.py, dev/toy/test-cover.sh, skills/workflow-delivery/scripts/cover.py
- ETA: 400 active minutes (estimate 319m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. The rows cover-lane, cover-claim, lvl-l1-cover, lvl-l1-select, lvl-l1-pin and lvl-table-refused pass on a full GitHub run of this goal's head, each seen red first on today's main.
2. No row is loosened, deleted, waived, moved to a later level or given a longer time limit or shard budget to get there.
3. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

Rows and how each is met (done line 1 reads "pass on a full GitHub run of this goal's head"):
- cover-lane, lvl-l1-cover, lvl-table-refused, lvl-l1-select: toy-only fixes plus two small cover fixes (below); each seen red on main (runs 46680039804 and 46665370505, reproduced in an isolated clone with its own HOME) and claimed green only from the full GitHub run at this head.
- lvl-l1-pin: met as already green on main runs 46680039804 and 46665370505 (owner ruling C1068); its row is unchanged and its toy shares the fixture, so it must also stay green on the head run.
- cover-claim: met by one named local full pass at this head, stated here with its exact command and result line (owner ruling C1068); the row is unchanged. Its toy was red on main (46 PASS / 13 FAIL) and is fixed (59 PASS / 0 FAIL).
Causes: stand-in workflow text in test-l1.py; the fake sh in test-lvl-table.py; stale variant edits left by task 23 in test-cover-lane.sh and test-cover.sh; the 60 s memline gap per inner run in test-l1.py select (the GitHub cause of its 900 s timeout is unproven until the head run).
Code changes (cover_claims.py, cover.py docstring), console C1075 and C1082: the cover reads the base's level record and the base's limits list, so a row the base moved off L0/L1 or lists nightly after the branch point is not claimed; an unreadable record fails closed to LIST.
Named looseners, accepted: W7 (owner QUICK-5 item 145): test-l1.py's reached L2 row and the row the base moved to L2 do not run before merge. W8: test-l1.py claims the private L1 row "hidden", because the pull request's L1 run picks every private row when the change reaches none, so it is a row the PR ran. Task 23's docs-only diff keeps its claim, so the cover-off control uses another code.
Rulings: C1068, C1075, C1082, C1084 (rule 7, diff 1366abf48e35 approved, plus the stricter delta).
Known non-goals: a row the base deleted or marked draft is still claimed from the branch's table; a stale local origin/<base> ref limits the claim like the skips lists. cover_claims.py is 6349 bytes (an earlier plan line said 6150).
