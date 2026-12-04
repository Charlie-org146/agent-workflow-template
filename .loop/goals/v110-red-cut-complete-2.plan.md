# Plan: v110-red-cut-complete-2 (#6045, #6096), revision after red-team pass 4

Files: skills/workflow-regression/scripts/regression.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Files: .loop/regression-red.tsv
Lines: 8 diff lines (regression.py 2: one line out, one in; regression.tsv 1 added; regression-relevel.tsv 1 added; regression-red.tsv 4: two out, two in)
Gates: none
Classes: tool change (regression.py memory check), one new defect row with its tool-written level entry, a red record

## Cause
regression.py:259 exempts a PR shard from the memory wait only with ids. Since 04ffde5be the real PR shard runs `regression.py run L1 --reuse --tier goal` with LOOP_PR_SHARD and no ids, so every PR shard and the tree job call wait_memory (:260-261) and pay memline's 60 s pairing sleep (#6096). cut-complete's toy makes about 23 inner heavy runs (known-timeout 2, skipped 2, row-limits 7, over-budget 6, tree-skip 4, tree-timeout 2), each in a fresh temp repo with no stored reading, so each pays 60 s, well past 900 s (#6045). After the fix 22 of them skip the wait on a runner (the tree runs only because GITHUB_ACTIONS reaches them: regression.yml:600, test-cut-complete.py:38); one stays, the nightly case at test-cut-complete.py:141.

## Fix (regression.py, one changed line)
`n` is parsed at :247, so nothing is captured. Change only :260 to (YES by C2392, relayed by operation-mac 23:31; the console's own words are not in this plan, operation-top to supply the quotation):
`if todo and heavy and not (os.environ.get("GITHUB_ACTIONS") == "true" and (n > 1 or args.tree)):`
`heavy` already drops ids shards. dev/toy/test-github-tests.py:79-81 stay green: :79, :80 heavy False (CALLS none); :81 (`--ids plain`, 0/1, no tree) heavy True and the new conjunct False, so CALLS memory,slot as today. The PR's checks at the fix head must show them green (row github-ids-nightly, .loop/regression.tsv:818). A machine run, numbered or tree, waits as it does now (done 1's last sentence, Verify by hand 1, OPS-16); on a runner a numbered shard (n > 1) or a --tree run skips. Done 1's "a PR shard" is read as n > 1 or --tree (the :250 condition); LOOP_PR_SHARD=0/1 is not a PR shard (C2379 (2)), and the PR notes state this reading. That reading conflicts with done 1's literal "(LOOP_PR_SHARD set, with or without --ids)" for a 0/1 run: goal-level, waits for operation-top. `heavy`, slots.acquire (:262), the split, the ids path and the swap stop are untouched; the line adds about 78 bytes (GRD-20 holds: 19074 of 20480). dev/toy/test-cut-complete.py, memline.py and limits are not edited (done 5).
The skip branch has no toy case of its own (no new toy case: C2339 (c) records no existing test changes, and done 5 bars editing the toy). It is proved indirectly: the fix head's PR shards run with no memory wait, read from the per-row time compare (done 4), and by the new row's 120 s on the fix head.

## The new row and its level entry
Added with the row tool, never by hand. operation-mac runs `regression.py add cut-complete-memory-6045 --level land --command '<below>' --goal DEL-26 --describe '<below>' --category defect --link https://github.com/Charlie-org146/agent-workflow-template/issues/6045` FIRST in step 2, on operation-top's GO (one read-only `gh api` label read of #6045, only if the entry lacks the src: token). The command holds single quotes: each is written `'\''` in the argument, and the tool stores the unescaped text, byte for byte the command below. A hand entry with reason `default` would make the levels check exit 2, so none is typed. `regression.py level <id> --refresh` is the repair.
After the add, check the diff: .loop/regression.tsv is a pure addition and no existing relevel line changes (done 5); otherwise stop and report. Check the same again after `red` (step 3(c)) rewrites the record. Then operation-mac sends the written relevel line to the console, and the ROW is committed only after the console's word.
- id: cut-complete-memory-6045; level: land; goal: DEL-26; category defect; link the full issue URL.
- command, byte for byte (one line, no tabs, as stored):
`{ timeout --version 2>&1 | grep -q GNU || { echo "SKIP: no GNU timeout"; exit 77; }; } && out=$(LOOP_TOY_ONLY=over-budget timeout 120 python3 dev/toy/test-cut-complete.py 2>&1); rc=$?; [ $rc -eq 0 ] || { printf '%s\n' "$out" | tail -20; if [ $rc -eq 124 ]; then echo "toy exit 124 (124: past 120 s)"; else echo "toy exit $rc"; fi; exit 1; }; printf '%s\n' "$out" | grep -qF "PASS: control: the same rows within the budget end green"`
- What wraps done 2's literal `LOOP_TOY_ONLY=over-budget timeout 120 python3 dev/toy/test-cut-complete.py` (Rule 2's form, not a done-line change): the GNU-timeout check ahead of it (exit 77 only where GNU timeout is missing); ` 2>&1` and the `out=$(...)` capture; `rc=$?`; a failure branch that prints the output's tail and a never-blank line naming the real rc ("(124: past 120 s)" only when rc is 124) and ends `exit 1`, so a PR shard reads FAIL, not a time cut (regression.py:269-272 moves rc 124 rows to cut); and the fixed-string grep of the PASS line (test-cut-complete.py:241) after exit 0. Not "the one addition".
- Red proof: FAIL, toy exit 124 in the log (the dispatch, regression.yml:709). The red log does not show the toy's lines.
- description: Given the over-budget case of cut-complete's toy on a runner, when its inner shard runs start, then the case ends within 120 s (issues #6045 and #6096). (It checks the 120 s bound, not that none waits.)
Limits: the row is never green on a machine, by design: under the runner-gated condition its inner runs wait 60 s each and `timeout 120` ends it; tests run on GitHub only (C2268). That red or SKIPPED state on machine lanes (the fallback when GitHub is down) has no issue, known-red entry or follow-up: goal-level, waits for operation-top. A lane without GNU timeout reads exit 77 as SKIPPED, then NOTRUNNABLE. Where the to-do issue opens: regression.py:298-303 collects the SKIPPED rows with no env flag and calls runs.notrun_todo, which opens one "To do on another machine: run 1 rows of <slug>" issue (slug is the branch after its first "/"; an open issue with that mark is reused), only with --live. The only in-repo `run --live` caller is workflows.py:335, run only when regression_runs is mac; this repo's config says actions. So no lane runs it with --live here; only a hand `--live` run on a machine without GNU timeout opens it. GitHub's ubuntu runners have GNU timeout, and regression.yml:709 maps 77 to SKIPPED without the issue. A Windows lane with GNU timeout may fail on os.symlink. GITHUB_ACTIONS is "true" on self-hosted runners too, so a machine registered as one would skip a real wait (every job runs on ubuntu-latest today): a limit.

## Toy nightly case (test-cut-complete.py:141)
No LOOP_PR_SHARD, so on a runner it waits once (60 s in a fresh repo). Not calculated; done 3's dispatch alone proves the 900 s fit.

## Steps and ETAs (active minutes). operation-mac does every push, dispatch, `add`, `red`, `gh` read, PR edit and Touches commit on operation-top's GO; the worker only commits plan and goal files.
1. Goal-file sections and plan. Done. ETA 15m.
2. `regression.py add` (operation-mac), diff check, relevel line to the console; commit the ROW after the console's word on C2339 (c) (the red head: row and entry, no fix). ETA 30m.
3. Seen-red (C2296): (a) one extra push of the red head by one explicit refspec after the private scan of its per-commit diffs and the sha sent to operation-top (R20); (b) one dispatch, target cut-complete-memory-6045; wait for it; (c) operation-mac runs `regression.py red cut-complete-memory-6045 --off-platform --runner linux-ci --commit <red sha>` (writes .loop/regression-red.tsv and seen_red; needs no network), diff-checks, and commits both. If the dispatch is green, stop and report. ETA 25m + 24m wait.
4. Commit the regression.py fix (one line). Commit the PR notes section with what is known then (first line, the reading of "a PR shard", red sha, red run id, red record line, rows changed by name, the wrapper around done 2's command, the -/+ pair). If a recorded advance rewrites the Touches line (none is expected before step 3; qa, ship and pr stay unrecorded), operation-mac commits the goal file, titled "Goal: v110-red-cut-complete-2 touches" and changing only that line, before the next push, including before 3(a). Rewrite-pair for .loop/regression-red.tsv (24 lines, 23 newlines, blank line 17, last line format-home with no newline): `-` blank 17; `-` format-home ("\ No newline at end of file"); `+` format-home with a newline; `+` the new row's line. ETA 35m.
5. Fix push, one explicit refspec (the second and last), after the per-commit scan and R20. Then the dispatch at the fix head, target cut-complete (done 3), not while the red run is in progress. ETA 25m wait.
6. The ONLY step that opens the PR: by hand from the goal file's notes after the private scan of the exact body text; the body takes the fix head's sha, the rows not run by PR checks (cut-complete among them) with the dispatch run id that did run it, the fix-head run ids and "## Gap list" (row cut-complete's command, .loop/regression.tsv:691, requires no exit status; .loop/regression-limits.tsv:5's reason goes stale; skills/loop-files.md:863 still says a land or nightly run waits for memory, which a runner's shard or tree run no longer does). Then check done 2's green half on the PR's shards: the new row PASS at the fix head; if it is red or LEFT, stop and report. ETA 36m + PR run 27m (max 52m).
7. Compare and the PR-body edit (done 4): artifacts of baseline run 47155325032 and of the fix head's PR run are both fetched with `gh run download` (check the baseline's still exist; no retention-days; if expired stop and report); state RAN, one value per row, same method both runs. If the total is not lower, stop and report to operation-top (a new done line is needed), "Fixes #6096" stays out, and the board.py note still records the stop. If lower, ONE PR-body edit adds "Fixes #6096" and the rows whose time drops (an outward write, on operation-top's GO, the edited body scanned again), then the board.py note with the PR url and head. ETA 25m.
After merge: operation-top reads main's next scheduled run (cron every 4 h) and reopens #6045 if cut-complete is red. ETA 10m.
Step sum (in step order 1-7 plus after merge): 15+30+49+25+35+63+25+10 = 252m; with the 25% margin 315m. goal.md:9's tool freeze estimate is 274m, 345m with margin; this plan's sum is the step estimate against it, unreconciled. The one-row dispatch (24m) comes from full-level history, unmeasured; GO waits are not counted.

## Proof
GitHub's checks at the exact head plus the two dispatches. Nothing runs locally (C2268). Network reads (operation-mac, on GO): the `add` label read, dispatch run ids, `gh run download` (both runs), the PR's checks.

## Safety items (rule 7)
- regression.py: one changed line, a runner's numbered shard or tree job.
- .loop/regression.tsv: the new row; its seen_red date.
- .loop/regression-relevel.tsv: the line the tool writes.
- .loop/regression-red.tsv: the whole-file rewrite and its -/+ pair (format-home's line changes): goal-level, waits for the console.
- Two billed dispatches (17 jobs each) and one PR run; the network label read; the PR-body edit; the machine-lane red of the row (limit above).
- No existing toy, limit or level changes. No PENDING is open; step 2 waits for the console's rule-7 word on C2339 (c), which names none of the regression.py change, seen_red, the red.tsv rewrite or the tool-written entry (goal-level, waits for operation-top and the console). An automatic plan approval counts for nothing (#5733).

## Search and adopt first (C2249, C2328)
See the goal file's Searched and Adopts lines. No network here, so they could not be checked or linked (goal-level, waits for operation-top).

## Answers to red-team pass 4 (by line number of the pass-4 reply; "fixed" here, "limit" stated, "goal-level" waits for operation-top)
- 1, 2 failure branch as a time cut: fixed: `exit 1`, real rc in the echo (row section).
- 3 trace: correct. 4 skip branch untested: fixed: indirect proof stated (Fix); no new toy case (C2339 (c), done 5).
- 5 two waits break the row: limit: stated under Limits (never green on a machine). 6 cost not tracked: goal-level.
- 7 self-hosted runners: limit: restored under Limits.
- 8 byte for byte: fixed: wrapper listed. 9 never silent: fixed; the "(124: ...)" legend only for rc 124; the PASS line cited.
- 10 ETA: fixed: order and goal.md:9 named. 11 PR step and board note on the stop path: fixed (step 7).
- 12 add and -/+ pair: correct. 13 PR notes: fixed (wrapper named, not "the one addition"). 14, 15 to-do issue where and when: fixed (Limits).
- 16 stale "PENDING lines": fixed (step 2).
- 17 done lines on GitHub: fixed: done 1 runner half indirect (Fix); machine half: waits by construction, no GitHub proof needed beyond tests :79-81; done 2 green half moved to step 6.
- 18 seen-red: correct. 19 Rule 3: fixed: no advance expected before step 3; owner and subject named (step 4).
- 20 new row: correct; the relevel check after red added. 21 C2339 (c): goal-level. 22 route A: correct (two pushes: red, fix, C2296).
- 23 safety items: fixed: dispatches, label read, machine-lane red added. 24 C2392 quote: goal-level (operation-top to supply words).
- 25 pop: correct; 0/1 vs done 1 literal: goal-level (Fix). 26 red head: correct, stop if green. 27 baseline download: fixed (step 7). 28 nightly: limit. 29 C2229: Rule 4 limit: pass-4 reads this commit; existing row 691 in the Gap list. 30 C2249: goal-level.
- 31, 32 done 2 green before the PR: fixed (step 6, stop and report). 33, 34 step 2 circular: fixed (add first, then the console). 35 relevel check after red: fixed. 36 owner of red: fixed (operation-mac). 37 Lines: fixed (breakdown). 38 loop-files.md:863: fixed: in the Gap list. 39 description: fixed. 40 pass-1 limits: fixed: restored (self-hosted above; REG-4 one row per script: limit, done 2 freezes a separate row, rows 4 and 5 both run test-docs.sh; unproven no-GNU skip: limit, ubuntu has GNU timeout; row time: limit, 20-40 s estimate, measured by the dispatch; machine lane slots: limit, inner runs nest under a held slot).
- 41 regression-flaky: limit: it runs only on a failed same-repo PR run and files only for flaky- artifacts, one issue per security row flip; a red new row files nothing. 42 limits:5 stale: goal-level (owner and ID needed).
- 43-95 (pass-3 answers, in order): 43, 44, 45, 46 correct or fixed; 47 B7: fixed by the runner gate; 48-49 correct; 50 add: fixed; 51 -/+ pair: fixed; 52 Touches: fixed (step 4); 53 PR notes frozen heading: goal-level, unverified claim (goal.md:13 freezes only the done lines): operation-top to rule; 54 steps 6/7: fixed; 55 ETA: fixed; 56 stale text: fixed; 57-62 correct; 63 OPS-16: correct under the gate; 64-72 as answered; 73 quoting: fixed; 74 silent PASS line: limit; 75-80 as answered; 81 owner of downloads: fixed; 82-95 as answered; ones marked partly answered above are fixed by the items they name.
- 96 READ line: nothing to answer.

## Checks (sizing rule, size large)
CHECK: plan-review full 3
CHECK: red-team full 2
