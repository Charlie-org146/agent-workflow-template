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
- cover-claim: met by one named local full pass at this head (owner ruling C1068): `bash dev/toy/ci-env.sh bash dev/toy/test-cover.sh cover` in a scratch clone with its own HOME gave rc=0, 59 PASS, 0 FAIL at head 643f552c3. The row is unchanged. Its toy was red on main (46 PASS / 13 FAIL). This local pass is not a GitHub pass.
Causes: stand-in workflow text in test-l1.py; the fake sh in test-lvl-table.py; stale variant edits left by task 23 in test-cover-lane.sh and test-cover.sh; the 60 s memline gap per inner run in test-l1.py select (the GitHub cause of its 900 s timeout is unproven until the head run).
Code changes (cover_claims.py, cover.py docstring), the console C1075 and C1082: the cover reads the base's level record and the base's limits list, so a row the base moved off L0/L1 or lists nightly after the branch point is not claimed; an unreadable record fails closed to LIST.
Named changes, W1 to W8 (each in the rule-7 diff approved by the console):
- W1: a row the base moved to another level after the branch point is no longer claimed (fixed in cover_claims.py, not a loosening).
- W2: an unproven row (no seen-failing date) is claimed by the pull request run, which fails it there (UNPROVEN, exit 1; runs.py unproven, regression.py exit code); the toy now asserts exactly that.
- W3: the L0 row a change reaches is claimed by the pull request run (task 23, done line 1); test-lvl-table.py asserts covered ["alpha","beta"], local [].
- W4: the toy memory settings are narrowed to LOOP_FREE_PCT=100 and LOOP_MEMLINE_GAP=0, set only in test-l1.py select and flaky, restored afterwards; no min_free_memory_gb knob.
- W5: test-cover-lane.sh and test-cover.sh keep the older every-row workflow fixture (a reviewed text) as their base, with their stale variant edits retargeted and a failed edit now failing cleanly.
- W6: the "documents-only diff turns the cover off (DOC)" assert is replaced by exact values for task 23's behaviour (the claim is kept, no local lane).
Named looseners, accepted: W7 (owner QUICK-5 item 145): test-l1.py's reached L2 row and the row the base moved to L2 do not run before merge. W8: test-l1.py claims the private L1 row "hidden", because the pull request's L1 run picks every private row when the change reaches none, so it is a row the PR ran. Task 23's docs-only diff keeps its claim, so the cover-off control uses another code.
Rulings: C1068, C1075, C1082, C1084, C1085 (the stricter delta accepted) (rule 7, diff 1366abf48e35 approved, plus the stricter delta).
Known non-goals: a row the base deleted or marked draft is still claimed from the branch's table; a stale local origin/<base> ref limits the claim like the skips lists. cover_claims.py is 6349 bytes (an earlier plan line said 6150).
