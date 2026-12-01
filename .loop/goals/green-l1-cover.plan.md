# green-l1-cover: plan

Files: dev/toy/test-l1.py, dev/toy/test-cover-lane.sh, dev/toy/test-lvl-table.py
Lines: 250
Gates: the full GitHub run at the head, console rule-7 record on the toy diff
Classes: none

Goal: the rows cover-lane, lvl-l1-cover and lvl-table-refused (and lvl-l1-select's timeout) pass on a full GitHub run of this goal's head, each seen red first on today's main. lvl-l1-pin is met as already green (main runs 46680039804 and 46665370505) and cover-claim is met by one named local full pass at the goal's head (owner ruling C1068); neither row is touched. No row is loosened, deleted, waived, moved to a later level or given a longer limit. Only toy files change.

## Causes found (read-only, isolated clone with its own HOME)

1. lvl-l1-cover: `dev/toy/test-l1.py` writes a stand-in workflow text (`OURS`, line 23) that hashes to none of the five reviewed texts in `cover.py` `WF_SHA`, so the cover reports WF and runs local. The committed `.github/workflows/regression-pr.yml` is the reviewed fifth text (sha1 0aae2127...). lvl-l1-pin and the flaky case share that fixture.
2. lvl-table-refused: its toy is `dev/toy/test-lvl-table.py` (not test-l1.py). Its fake `sh` returns 128 for `git show origin/main:.github/workflows/regression-pr.yml`, so `mode_of` gives "" and the cover reports WF (`([], [], 'WF')`, "an L0 row stays on the local lane"). It has no connection to `OURS`; it needs its own change and is a Touch added by operation-mac.
3. cover-lane: `dev/toy/test-cover-lane.sh` copies the older every-row text (`dev/toy/regression-pr-every-row.fixture.txt`, a reviewed text, `WF_SHA[3]`). Task 23 (04ffde5be) switched the toy to that fixture but left three variant edits written for the older committed text: `run L1 --reuse --tier goal` is absent and the shard job's `timeout-minutes` is 45, not 30. The first `wf` aborts on `assert a in t`, leaves the toy on main, and the next `unwf` reverts the workflow commit, so later cases cascade. DEVIATION from the first plan: the toy keeps the every-row fixture as its base text (it is reviewed text, read from the repo file at run time, not a pasted copy), because every one of its asserts is written for the every-row mode and stays exact and unchanged; arming a levelled table for the committed reached-row text is not needed and was not built.
4. lvl-l1-select (fallback: if the GitHub run still shows it past its limit, get the runner log, file a finding or a new goal for the real cause, and never raise the limit): the real cause, proven in the clone, is `memline.gap()` (default 60 s): each inner `regression.py run` sleeps one gap in `steady(wait=True)`, and the toy makes 14 or more runs. Other toys set `LOOP_FREE_PCT=100` and `LOOP_MEMLINE_GAP=0` (test-hands-off.py, test-lane-once.py, test-cover-lane.sh). With both set, `test-l1.py select` finishes in 9.9 s. The GitHub cause of its 900 s timeout is still unproven until the full GitHub run at the head.

## Build steps, in order (toy files only, all uncommitted until the console's rule-7 record on one exact diff)

1. `dev/toy/test-l1.py`: the fixture (`levelled()`, shared by select, cover, pin and flaky) writes the committed `.github/workflows/regression-pr.yml` byte for byte at run time (no pasted copy; the cover hashes it, so a later reviewed edit turns the toy red until `WF_SHA` gains its hash, a tripwire by design); it writes `.loop/config.json` with `min_free_memory_gb` 0 and sets `LOOP_FREE_PCT=100` and `LOOP_MEMLINE_GAP=0` at the top; `dev/toy/lvl_fixture.py` is not touched. `test-l1.py pin` and `flaky` are run locally too and must still pass on the GitHub run at the head.
2. `dev/toy/test-cover-lane.sh`: keeps the every-row fixture as its base; the three stale variant edits are retargeted to text it has (`regression.py ids --but-skips)`, shard `timeout-minutes: 45`); each variant first checks its text exists, and a missing text prints a FAIL, restores `feat` and skips `unwf`, so it never reverts the workflow commit (proven with a bogus variant). Assert changes, each exact: the cover no longer reads regression-limits.tsv, so the unread-list case reads the skips list (LIST) with an added control that an unreadable limits list changes nothing; the nightly row `n` joins the toy's skips list so every n,s assert keeps its value; an unproven row is claimed by the pull request run (which fails it there) instead of staying local.
3. `dev/toy/test-lvl-table.py`: the fake `sh` serves the committed workflow text, a two-row table and a PLAN `pr` list; "an L0 row stays on the local lane" moves to the exact value covered ["alpha","beta"], local [], code "" (the reached-row cover claims the reached L0 row too).
4. Moved asserts in test-l1.py cover_line are exact-value moves (old to new): covered ["one"] / local ["two","zero"] -> ["hidden","one","zero"] / []; "COVERED 1 rows" -> "COVERED 3 rows by L1" and "running 0 locally"; seen[1:]==[None] -> seen==[None]; the cover-off case uses facts code "RUNS" instead of "DOC" (a docs-only diff now keeps its claim). The assert "the cover claims no row the base moved to another level after the branch point" cannot hold as written: the reached-row cover takes its rows from `pr`, which `cover_claims.py` PLAN computes from the branch's own `.loop/regression.tsv` and levels (`planned("L1", None)` on the checked-out tree), never from `origin/<base>`'s levels (`select`, cover_claims.py). So that property no longer exists in the code as the old text had it. It is named as a loosening for the console, and an ADDED case keeps what the current cover does honour: a level change on the branch's own table (a row moved to L2 on the branch before the cover runs) is not claimed. The old assert becomes the exact value of today's behaviour.
5. Send operation-mac one diff of all toy changes with the moved-assert list (old to new) and the named loosenings before any commit.

## Tests (each seen red first on today's main)

The existing rows: `python3 dev/toy/test-l1.py cover`, `python3 dev/toy/test-l1.py select`, `bash dev/toy/ci-env.sh bash dev/toy/test-cover-lane.sh`, and the row lvl-table-refused's command. Red on main is the GitHub runs above (46680039804, 46665370505) and the same failures reproduced in /private/tmp/gl1c. Green is claimed only from the full GitHub run at the head, naming the command.

## What could break

The toys read from the committed workflow, so any later reviewed change to `regression-pr.yml` changes what they exercise (intended). The cover mode change in cover-lane may move many asserts; each is kept at its old strength. lvl-l1-select may still time out on GitHub if the memory gate is not its cause.

## Out of scope

lvl-l1-pin and cover-claim (met by ruling C1068; the PR notes cite C1068 and name main runs 46680039804 and 46665370505 for pin and one named local pass for cover-claim), any change to cover.py, completion.py, regression-pr.yml or any row line, limit, level or shard budget.

PENDING: none
