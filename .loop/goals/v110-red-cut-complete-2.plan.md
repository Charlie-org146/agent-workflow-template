# Plan: v110-red-cut-complete-2 (#6045, #6096)

Files: skills/workflow-regression/scripts/regression.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Lines: 8
Gates: none
Classes: tool change (regression.py memory check), one new defect row, one level-record line

## Cause (from the red-team reply and the code)
regression.py:259 exempts a PR shard from the memory wait only with ids (`not (ids and (n > 1 or args.tree))`). Since 04ffde5be the real PR shard runs `regression.py run L1 --reuse --tier goal` with LOOP_PR_SHARD and no ids, so every PR shard and the tree job call wait_memory (regression.py:260-261) and pay memline's 60 s pairing sleep (#6096). cut-complete's toy makes about 13 such inner heavy runs (~780 s plus the rows' sleeps), which passes 900 s (#6045). A low-memory runner is not needed to explain it.

## Fix (one line in regression.py, near :259)
regression.py:247 pops LOOP_PR_SHARD (`os.environ.pop("LOOP_PR_SHARD", "0/1")`), so by :259 it is gone (plan reviews 1-3). Capture it first: `shard = os.environ.get("LOOP_PR_SHARD")` just above :247 (a value like "0/1" still counts as set). `heavy` and the slots.acquire at :262 stay as they are. Change only :260 to `if todo and heavy and not (shard or (args.tree and os.environ.get("GITHUB_ACTIONS") == "true")):` (GITHUB_ACTIONS read as automation.py:224 reads it; it is not popped and actions.row_env keeps it). A --tree run with no GITHUB_ACTIONS, and every other heavy machine run, still waits as now. dev/toy/test-cut-complete.py, memline.py and limits are not edited (done line 5).

## The new row (appended at the end of .loop/regression.tsv, a pure addition so row_approval sees no `-` line)
Tab-separated: id, level, command, goal, seen_red, description, category, link.
- id: cut-complete-memory-6045
- level: land
- command: `( command -v timeout >/dev/null 2>&1 || { echo "SKIP: no GNU timeout"; exit 77; }; out=$(LOOP_TOY_ONLY=over-budget timeout 120 python3 dev/toy/test-cut-complete.py 2>&1) && printf '%s\n' "$out" | grep -qF "PASS: control: the same rows within the budget end green" )` (rule 2: exit 0 of timeout and the toy is required first, then the over-budget PASS line; exit 77 is a skip, not a fail, with no GNU timeout; no forced free-memory value)
- goal: DEL-26
- seen_red: empty; the owed or --off-platform red record below fills it
- description: Given a PR shard run on a runner, when the over-budget case of cut-complete's toy starts its inner shard runs, then none waits on memory and the case ends within 120 s (issue 6045; the same wait costs each PR shard 60 s, issue 6096).
- category: defect
- link: https://github.com/Charlie-org146/agent-workflow-template/issues/6045
.loop/regression-relevel.tsv gets, appended: `cut-complete-memory-6045	land	L1	none				default	` (same shape as its neighbors).

## Toy nightly case (test-cut-complete.py:141)
That case runs `regression.py run nightly --timeout 30` with no LOOP_PR_SHARD, so on a runner it still waits on memory once: at most one 60 s pairing sleep (none if a stored reading exists), then its row runs. It stays inside cut-complete's 900 s row limit: the other cases no longer wait, so the toy's total is that one wait plus its own rows' sleeps, about 2-3 minutes. The build's dispatch proves it (done line 3).

## Steps and ETAs (active minutes; a regression.yml dispatch took 20-24 min, a regression-pr run 24-27 min, max 52)
1. Commit the goal-file sections and this plan (with the Touches line already there). Done at this commit. ETA 15m.
2. Edit regression.py (one condition) and add the row and level line; commit. Rule 7 console record C2339 (c) first, quoted: "new defect row #6045 and its relevel line, no existing test changes. APPROVED." It stands only if the diff matches the frozen lines. ETA 45m.
3. Seen-red step (C2296), its own step; each push and dispatch on operation-top's GO: (a) commit the row and level line without the regression.py change as a red head and make one extra push of it to this goal's own branch by one explicit refspec; (b) one dispatch of regression.yml on that branch with target set to the row id cut-complete-memory-6045 only (the row is in the branch's table; a non-main dispatch files no issues); (c) `regression.py red cut-complete-memory-6045 --off-platform --runner linux-ci --commit <red sha>` records the red from that run; it writes .loop/regression-red.tsv (C2341) and may edit the row's seen_red in .loop/regression.tsv: commit that edit before the fix push, or the fix head prints UNPROVEN and the PR checks go red. Touches needs .loop/regression-red.tsv: `goal.py touches --add` was REFUSED to this worker (WORKER_SELF_REPAIR), so operation-mac adds it before step 3. Do not push the fix head while the red dispatch runs (the workflow cancels an in-progress run on the same ref). If the red dispatch comes back green (a stored memory reading can skip the 60 s sleep), stop and report; (d) then the fix push. The PR notes name every extra push, the dispatch run id and the red record line. ETA 25m of work plus the dispatch wait 24m (up to 52m).
4. Second dispatch, at the fix head, target cut-complete (a row id, not a whole level), on operation-top's GO (done 3). The row must pass within its limit. ETA 25m wait. If it is still red the cause is not closed: stop and report; a second push needs a new GO and a new review round.
5. Per-row time compare (done 4): download the t.tsv artifacts of a PR run at the fix head and of PR run 47155325032, total the rows both ran, name the rows whose time drops in the PR notes. "Fixes #6096" goes in the PR only if the fix head's total row time is lower (Rule 1). ETA 25m.
6. Fill the goal file's PR notes (first line, red sha and run id, red record line, fix sha, rows changed by name, not-run-here list, board.py note line, gap list); commit it before the fix push (rule 3). ETA 20m.
7. LAST step (operation-mac does the pushes, not the worker; ETA 36m, total about 215m of work, goal ETA 345m with margin): route A: push the named head by one explicit refspec on operation-top's GO (R20), never --no-verify; open the PR by hand from the goal file's PR notes after the private scan of the exact body text; GitHub's checks at the exact head are the proof; the PR names the rows 'not run here' read from regression.yml and the PR's checks at the fix head; a board.py note with the PR url and head; qa, ship and pr stay unrecorded in the tool; the PR cites C2339 and the dispatch run ids. Gap list (C2329): the PR body carries "## Gap list" before any merge ask.

## Proof
GitHub's checks at the exact head, plus the two dispatches (seen-red at the red head, target the row id; fix head, target cut-complete). Nothing runs locally (C2268). After merge, main's next scheduled cut-complete run should be green; if not, #6045 is reopened.

## Safety items (rule 7; console record C2339 (c) before any commit of them)
- skills/workflow-regression/scripts/regression.py: a tool change, limited to a runner's PR shard and tree job.
- .loop/regression.tsv: one new row, cut-complete-memory-6045 (defect, #6045); no existing row changes.
- .loop/regression-relevel.tsv: one new level line for that row.
- No existing test or toy changes. Not touched: dev/toy/test-cut-complete.py, memline.py, row limits.

## Search and adopt first (C2249, C2328)
In the goal file's Searched and Adopts lines: adopts GitHub's GITHUB_ACTIONS=true marker as automation.py:224 reads it; no package (ci-info, ci.py are broader than needed).

## Checks (sizing rule, size large)
CHECK: plan-review full 3
CHECK: red-team full 2
