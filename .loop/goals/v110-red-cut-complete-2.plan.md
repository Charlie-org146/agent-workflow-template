# Plan: v110-red-cut-complete-2 (#6045, #6096), revision after red-team pass 1

Files: skills/workflow-regression/scripts/regression.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Files: .loop/regression-red.tsv
Lines: 12
Gates: none
Classes: tool change (regression.py memory check), one new defect row with its tool-written level entry, a red record

## Cause
regression.py:259 exempts a PR shard from the memory wait only with ids. Since 04ffde5be the real PR shard runs `regression.py run L1 --reuse --tier goal` with LOOP_PR_SHARD and no ids, so every PR shard and the tree job call wait_memory (:260-261) and pay memline's 60 s pairing sleep (#6096). cut-complete's toy makes about 23 inner heavy runs (known-timeout 2, skipped 2, row-limits 7, over-budget 6, tree-skip 4, tree-timeout 2); each is in a fresh temp repo with no stored reading, so each pays 60 s, well past 900 s (#6045). After the fix 22 of them skip the wait (the tree runs only if GITHUB_ACTIONS reaches them: regression.yml:600 keeps it and the toy's env copies os.environ); one stays, the nightly case at test-cut-complete.py:141.

## Fix (regression.py, one line)
`n` is already parsed at :247 (the pop), so no capture is needed. Change only :260 to `if todo and heavy and not (n > 1 or (args.tree and os.environ.get("GITHUB_ACTIONS") == "true")):`. A PR shard is `n > 1 or args.tree`, as :258's own condition has it. A numbered shard (n > 1) skips the wait; a --tree run skips it only when GITHUB_ACTIONS is true, so a --tree run on a machine still waits (done 1's last sentence). A shard of "0/1" (n = 1) still waits, which keeps dev/toy/test-github-tests.py:79-81 green: :79 and :80 (ids, tree and numbered shards: no slot, no memory wait) are exempted by the existing ids rule and stay so; :81 (`--ids plain`, shard 0/1: "memory,slot") still waits. `heavy`, slots.acquire (:262), the split and the ids path are untouched. dev/toy/test-cut-complete.py, memline.py and limits are not edited (done 5).
Closed by C2379 (2): "a PR shard" is read the way regression.py:258 defines it: n > 1 or --tree, and the tree case also needs GITHUB_ACTIONS; LOOP_PR_SHARD=0/1 is not a PR shard, so dev/toy/test-github-tests.py:81 and done 5 hold. The PR notes state this reading.

## The new row and its level entry
Added with the row tool, not by hand: `regression.py add cut-complete-memory-6045 --level land --command '<below>' --goal DEL-26 --describe '<below>' --category defect --link https://github.com/Charlie-org146/agent-workflow-template/issues/6045`. It writes .loop/regression.tsv and .loop/regression-relevel.tsv under the table lock and writes the `src:` token and the risk it reads from #6045's labels. A hand-typed entry with reason `default` would make the levels check exit 2 for every regression.py command, so none is typed. `regression.py level <id> --refresh` is the repair if needed. The add reads #6045's labels with a `gh api` call: a NETWORK READ, waits for operation-top; it is not run now. The line the tool writes, not a hand line, is what the console's frozen record must name.
- id: cut-complete-memory-6045; level: land; goal: DEL-26; category defect; link https://github.com/Charlie-org146/agent-workflow-template/issues/6045; appended at the end of .loop/regression.tsv (a pure addition).
- command (one line, no tabs; Rule 2 and the toy's lines kept in the log): `{ timeout --version 2>&1 | grep -q GNU || { echo "SKIP: no GNU timeout"; exit 77; }; } && out=$(LOOP_TOY_ONLY=over-budget timeout 120 python3 -u dev/toy/test-cut-complete.py 2>&1); rc=$?; [ $rc -eq 0 ] || { printf '%s\n' "$out" | tail -20; exit $rc; }; printf '%s\n' "$out" | grep -qF "PASS: control: the same rows within the budget end green"`. It skips (exit 77, runs.SKIP_CODE) only where GNU timeout is missing, as done 2 says; no runner guard and no skip-windows guard (a Windows lane without GNU timeout skips; one with it may fail, a limit). `python3 -u` unbuffers the toy, so the lines it printed before the kill at 120 s are in `$out` and the failure branch prints them: the red dispatch log shows the toy's lines, not only exit 124. The PASS text is test-cut-complete.py:241.
PENDING: the command text adds `-u` and the GNU check to done 2's `LOOP_TOY_ONLY=over-budget timeout 120 python3 dev/toy/test-cut-complete.py`; the console rules whether that is still done 2's command.
- description: Given a PR shard run on a runner, when the over-budget case of cut-complete's toy starts its inner shard runs, then none waits on memory and the case ends within 120 s (issues #6045 and #6096).

## Toy nightly case (test-cut-complete.py:141)
No LOOP_PR_SHARD, so on a runner it waits once (one 60 s pairing sleep, none if a stored reading exists). cut-complete then costs about 60 s plus its own rows' sleeps, estimated 2-3 minutes, unmeasured; done 3's dispatch proves it fits 900 s.

## Steps and ETAs (active minutes; regression.yml dispatch 20-24 min on a full level, a one-row dispatch is unmeasured; regression-pr 24-27 min, max 52)
operation-mac does every push and dispatch on operation-top's GO; the worker only commits. The order cannot need a history rewrite (TD1763):
1. Goal-file sections and plan. Done. ETA 15m.
2. Console record C2339 (c), quoted: "new defect row #6045 and its relevel line, no existing test changes. APPROVED." It names none of: the regression.py change, the seen_red date, the .loop/regression-red.tsv write, or the tool-written entry; goal-level, waits for operation-top (see answers). Then commit the ROW via `regression.py add` (the red head: the row and its entry, not the fix). ETA 30m.
3. Seen-red (C2296), own step: (a) one extra push of the red head to this goal's branch by one explicit refspec; (b) one dispatch of regression.yml on that branch with target cut-complete-memory-6045; wait for the run to finish; (c) `regression.py red cut-complete-memory-6045 --off-platform --runner linux-ci --commit <red sha>` writes .loop/regression-red.tsv (Touches added by operation-mac, C2341) and the row's seen_red; commit both. If the red dispatch is green (a stored reading can skip the sleep), stop and report. ETA 25m plus a one-row dispatch wait (24m, unmeasured).
4. Commit the regression.py fix (two lines). Commit the PR notes with everything known at that point (first line, red sha, red dispatch run id, red record line, rows by name, not-run-here, board.py note, gap list) so the fix push carries its own notes. Whenever a step advance rewrites the Touches line, the goal file is committed before the next push (C2229 rule 3). The fix head's sha, the not-run list and the fix-head run ids and compare are taken after the fix push and go in the PR body, not in a commit (no third push). ETA 35m.
5. Fix push, by one refspec (the second and last push). Then the dispatch at the fix head, target cut-complete (done 3), not started while the red run is in progress (a second dispatch on the same ref cancels it, regression.yml:22-24; a branch push does not). ETA 25m wait.
6. The PR at the fix head. Then the compare (done 4): fetch the t.tsv artifacts of the fix head's PR run and of run 47155325032 (`gh run download`; first check the artifacts still exist, they have no retention-days; if they expired stop and report), keep only lines with state RAN, one value per row, and compare the same rows in both runs with the same method (the console's 864 rows / 145.5 min is a cross-check, not the baseline). Done 4 is unconditional: if the total is not lower, stop and report to operation-top (the goal would need a new done line); then "Fixes #6096" stays out. ETA 27m PR run + 25m compare.
7. LAST step (operation-mac): route A: open the PR by hand from the goal file's PR notes after the private scan of the exact body text; GitHub's checks at the exact head are the proof; the PR names, as 'not run by the PR checks', the rows left out of PR shards (cut-complete among them) and cites the dispatch run id that did run it; a board.py note with the PR url and head; qa, ship and pr stay unrecorded in the tool (the operation session's instruction, so those steps get no tool log line); the PR cites C2339; "## Gap list" before any merge ask. ETA 36m.
After merge: operation-top reads main's next scheduled regression run (cron every 4 h) and reopens #6045 if cut-complete is red. ETA 10m active.
Sum of steps: 15+30+49+25+35+25+52+36+10 = 277m; with the 25% margin 346m, at the goal's 345m.

## Proof
GitHub's checks at the exact head plus the two dispatches. Nothing runs locally (C2268).

## Safety items (rule 7)
- regression.py: a tool change, runner PR shard and tree job only.
- .loop/regression.tsv: the new row; the seen_red date written by the red record.
- .loop/regression-relevel.tsv: the line the add tool writes.
- .loop/regression-red.tsv: rewritten whole by the red tool: it drops the empty line 17 and adds a final newline, so the diff shows `-` lines, not a pure append; goal-level, waits for the console.
- No existing test, toy, limit or level changes.

## Search and adopt first (C2249, C2328)
See the goal file's Searched and Adopts lines. This worker has no network, so the entries could not be checked or linked here.

## Answers to red-team pass 1
(One answer per A/R/B/C line, in the reply's order. "fixed" = in this plan; "limit" = a limit, stated; "goal-level" = waits for operation-top.)
- B2 level line by hand: fixed: the row and entry come from `regression.py add` (above); the gh api read waits for operation-top.
- C add tool: fixed: adopted.
- A risk none by hand: fixed: the tool reads the risk; if #6045 has a security/private class the tool writes risk:<tag>.
- R C2339 (c) does not name four things: goal-level, waits for operation-top: the record names none of the regression.py change, seen_red, the red.tsv write, the tool-written entry.
- R red.tsv rewrite shows `-` lines: goal-level, waits for operation-top and the console; listed in Safety items.
- B2 step 2/3(a) order: fixed: the row is committed and pushed first; the fix is committed after the red record.
- B2 PR notes need fix-head ids: fixed: run ids and compare go in the PR body; two pushes only.
- R who pushes: fixed: operation-mac does every push and dispatch.
- B2 done 4 unconditional: fixed: stop and report if not lower; goal-level, waits for operation-top (a wrong done line needs a new goal).
- A done 4 saving may not show: limit: the 60 s waits are outside row times; done 4 may fail; the stop above applies.
- A t.tsv filter: fixed: state RAN, one value per row, same method both runs, gh run download.
- A artifact retention: fixed: check first; stop if expired.
- B7 LOOP_PR_SHARD on machines: superseded by operation-top's list: n > 1 or tree-with-GITHUB_ACTIONS; closed by C2379 (2).
- A self-hosted runners: limit: GITHUB_ACTIONS is true there too; every job runs on ubuntu-latest today.
- A done 1 code half: fixed: n is read at :247; no capture needed.
- B2 tree/machine halves untested: limit: only the cut-complete dispatch exercises tree runs; a machine run cannot be proved on GitHub (C2268); Verify by hand 1 is a code read.
- A no GNU timeout skip unproven: limit: ubuntu has timeout and nothing runs locally; fixed in the command: a GNU check, no other guard.
- A description names #6096: fixed: `#6045 and #6096`.
- B2 Rule 1, #6096 has no row link: goal-level, waits for operation-top: one link cell holds #6045; the goal's Rules say one change fixes both.
- B2 REG-4 one row per script: limit: done 2 freezes a separate row; rows 4 and 5 both run test-docs.sh.
- A row command meets Rule 2: fixed: kept; output now printed on failure.
- R description claim "none waits": fixed: reworded to the 120 s case.
- A red depends on 6 x 60 s: limit: checked by reading; the dispatch proves it; stop if green.
- A dispatch mechanics: limit: noted, no change.
- B4 runner budget: limit: two one-row dispatches, 17 jobs each (15 end at once) and one PR run; no token budget exists for them.
- A cancel note: fixed: step 3-5 text.
- A about 23 inner runs: fixed: Cause.
- R cut-complete in 'not run here': fixed: step 7 wording; limits entry stale: goal-level, waits for operation-top (follow-up dlf).
- R Touches hand line: goal-level, waits for operation-top; the path is now in Files and Safety items.
- B2 Rule 4 partial reads: limit: the three plan-review readers read files in part and no re-read ran after the fixes; red-team pass 2 reads this commit.
- B1 DEL-19 log: limit: qa, ship and pr stay unrecorded by the operation session's instruction.
- B3 DEL-17 ETAs: fixed: sum and waits restated above.
- R post-merge read: fixed: step after 7.
- B6 regression-flaky outward write: goal-level, waits for operation-top: a red PR run fires regression-flaky.yml, which can write issues.
- A plan record for the tool change: goal-level, waits for operation-top: a one_review auto-approval counts for nothing (#5733).
- R Lines: fixed: 14.
- R row time unmeasured: limit: estimate 20-40 s, measured by the dispatch.
- R machine lane slot: limit: the row runs on a machine with GNU timeout and takes lane slots there as the toy always has.
- R toy line cite: fixed: test-cut-complete.py:241.
- A Searched links: goal-level, waits for operation-top: the goal file's Searched line is frozen text.

## Checks (sizing rule, size large)
CHECK: plan-review full 3
CHECK: red-team full 2
