# Plan: v110-red-cut-complete-2 (#6045, #6096), revision after red-team pass 3

Files: skills/workflow-regression/scripts/regression.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Files: .loop/regression-red.tsv
Lines: 12 (regression.py 1 changed line; regression.tsv 1 added row; relevel 1 added line; regression-red.tsv about 4 diff lines)
Gates: none
Classes: tool change (regression.py memory check), one new defect row with its tool-written level entry, a red record

## Cause
regression.py:259 exempts a PR shard from the memory wait only with ids. Since 04ffde5be the real PR shard runs `regression.py run L1 --reuse --tier goal` with LOOP_PR_SHARD and no ids, so every PR shard and the tree job call wait_memory (:260-261) and pay memline's 60 s pairing sleep (#6096). cut-complete's toy makes about 23 inner heavy runs (known-timeout 2, skipped 2, row-limits 7, over-budget 6, tree-skip 4, tree-timeout 2), each in a fresh temp repo with no stored reading, so each pays 60 s, well past 900 s (#6045). After the fix 22 of them skip the wait (the tree runs only because GITHUB_ACTIONS reaches them: regression.yml:600, test-cut-complete.py:38); one stays, the nightly case at test-cut-complete.py:141.

## Fix (regression.py, one changed line)
`n` is parsed at :247, so no capture is needed. Change only :260 to operation-top's text:
`if todo and heavy and not (os.environ.get("GITHUB_ACTIONS") == "true" and (n > 1 or args.tree)):`
`heavy` already drops ids shards, so dev/toy/test-github-tests.py:79-81 stay green (:79, :80: heavy False, CALLS none; :81 shard 0/1 no tree: the new conjunct is True, so CALLS memory,slot as today). A machine run, numbered or tree, waits as it does now (done 1's last sentence, Verify by hand 1, OPS-16); on a runner a numbered shard (n > 1) or a --tree run skips the wait. `heavy`, slots.acquire (:262), the split, the ids path and the per-row swap stop are untouched; the line adds about 78 bytes (GRD-20 holds). The Safety items, Classes and Verify by hand 1 describe a runner-only change, as this text does. Done 1's "a PR shard" is read as n > 1 or --tree (the :250 condition `args.tree or n > 1`), and LOOP_PR_SHARD=0/1 is not a PR shard (C2379 (2)); the PR notes state this reading. dev/toy/test-cut-complete.py, memline.py and limits are not edited (done 5).
PENDING: the :260 condition, operation-top's proposed text `if todo and heavy and not (os.environ.get("GITHUB_ACTIONS") == "true" and (n > 1 or args.tree)):`, is for the console: it differs from the ungated n > 1 reading C2379 (2) closed.

## The new row and its level entry
Added with the row tool, never by hand: operation-mac runs `regression.py add cut-complete-memory-6045 --level land --command '<below>' --goal DEL-26 --describe '<below>' --category defect --link https://github.com/Charlie-org146/agent-workflow-template/issues/6045` in step 2, on operation-top's GO, after the console's rule-7 word; the worker does not. The add reads #6045's labels with one read-only `gh api` call (a network read; it runs only if the entry lacks the src: token; with no read the tool refuses before writing) and writes the risk and the `src:` token. A hand-typed entry with reason `default` would make the levels check exit 2 for every regression.py command, so none is typed. `regression.py level <id> --refresh` is the repair. The line the tool writes, not a hand line, is what the console's frozen record must name. The command holds single quotes (`printf '%s\n'`): operation-mac writes each as `'\''` in the --command argument; the line the tool writes is checked against the command below.
After the add, check the diff: .loop/regression.tsv is a pure addition (edit_rows appends), and no existing relevel line changes (done 5); otherwise stop and report.
- id: cut-complete-memory-6045; level: land; goal: DEL-26; category defect; link the full issue URL above.
- command (one line, no tabs; Rule 2; never silent): `{ timeout --version 2>&1 | grep -q GNU || { echo "SKIP: no GNU timeout"; exit 77; }; } && out=$(LOOP_TOY_ONLY=over-budget timeout 120 python3 -u dev/toy/test-cut-complete.py 2>&1); rc=$?; [ $rc -eq 0 ] || { printf '%s\n' "$out" | tail -20; echo "toy exit $rc (124: past 120 s)"; exit $rc; }; printf '%s\n' "$out" | grep -qF "PASS: control: the same rows within the budget end green"`. Exit 77 (runs.SKIP_CODE) only where GNU timeout is missing, as done 2 says. The failure branch always prints a non-blank line, so a failing row is not rerun by the quiet-row path (regression.yml:469-470) and the log names exit 124. The red proof is the row's FAIL (exit 124); the plan does NOT claim `-u` puts the toy's lines in the red log (at the red head the toy is killed before its first check() prints). C2384: this command, with `-u` and the GNU-timeout check, is still done 2's command; the PR notes name both additions.
PENDING: whether `python3 -u` stays in the row command, given it does not show the toy's lines at the red head; for the console.
- description: Given a PR shard run on a runner, when the over-budget case of cut-complete's toy starts its inner shard runs, then none waits on memory and the case ends within 120 s (issues #6045 and #6096).
Limits: a machine lane without GNU timeout reads the exit 77 as SKIPPED with no env flag; regression.py then calls it NOTRUNNABLE and, with --live, opens a "To do on another machine" issue (runs.py:356-373): goal-level, waits for operation-top (GRD-5). On a machine lane with GNU timeout the row runs and, under the :260 text above, the toy's inner runs wait 60 s each and the row fails (6 x 60 s): goal-level, waits for operation-top (pass 3 B7 C; this is the cost of the runner-gated condition). A Windows lane with GNU timeout may fail on os.symlink.

## Toy nightly case (test-cut-complete.py:141)
No LOOP_PR_SHARD, so on a runner it waits once (one 60 s gap in a fresh repo). The toy then costs that wait, about 40 inner Python starts and the rows' own 2-4 s sleeps: under a few minutes, uncounted. Done 3's dispatch alone proves it fits 900 s.

## Steps and ETAs (active minutes; operation-mac does every push, dispatch, `add`, `gh` read and PR edit on operation-top's GO; the worker only commits)
1. Goal-file sections and plan. Done. ETA 15m.
2. After operation-top's and the console's word on C2339 (c) and the PENDING lines: `regression.py add` (operation-mac), then commit the ROW and its entry (the red head: row and entry, no fix). ETA 30m.
3. Seen-red (C2296), own step: (a) one extra push of the red head by one explicit refspec, after the private scan of its per-commit diffs and the sha sent to operation-top (R20); (b) one dispatch of regression.yml on that branch, target cut-complete-memory-6045, and wait for it to finish (the red run runs the toy twice if its text were blank; the command above avoids that); (c) `regression.py red cut-complete-memory-6045 --off-platform --runner linux-ci --commit <red sha>` writes .loop/regression-red.tsv and the row's seen_red; commit both. If the red dispatch is green, stop and report. ETA 25m + 24m wait.
4. Commit the regression.py fix (one line). Commit the PR notes section with what is known then (first line, the reading of "a PR shard", the red sha, red run id, red record line, rows changed by name, both command additions, the -/+ pair below); not the fix head's sha, the not-run list or the board.py note (they need the fix push or the PR). If a step advance rewrites the Touches line, operation-mac commits the goal file, titled "Goal: v110-red-cut-complete-2 touches" and changing only that line, before the next push (C2229 rule 3), including before step 3(a). ETA 35m.
   PR-notes item for .loop/regression-red.tsv (the tool rewrites the whole file, runs.py:306-309; it has 24 lines, 23 newlines, an empty line 17 and no final newline; the last line is format-home, not unproven-blocks): `-` the blank line 17; `-` format-home's line ("\ No newline at end of file"); `+` format-home's line with a newline; `+` the new row's line.
5. Fix push, one explicit refspec (the second and last push), after the per-commit scan and R20. Then the dispatch at the fix head, target cut-complete (done 3), not while the red run is in progress (a second dispatch on the same ref cancels it). Done 2's green half is shown by the PR shard run at the fix head (the new row is land, L1). ETA 25m wait.
6. The ONLY step that opens the PR: by hand from the goal file's PR notes after the private scan of the exact body text; GitHub's checks at the exact head are the proof; the body takes the fix head's sha, the rows not run by PR checks (cut-complete among them) with the dispatch run id that did run it, the fix-head run ids and "## Gap list" (including that row cut-complete's own command, .loop/regression.tsv:691, requires no exit status, and that .loop/regression-limits.tsv:5's reason goes stale). ETA 36m + PR run 27m (max 52m).
7. Compare and the PR-body edit (done 4): check the artifacts of run 47155325032 still exist (no retention-days; if expired stop and report), `gh run download` the fix head's PR-run artifacts, keep state RAN, one value per row, same method on both runs. Done 4 is unconditional: if the total is not lower, stop and report to operation-top (the goal needs a new done line) and "Fixes #6096" stays out. If lower, ONE PR-body edit adds "Fixes #6096" and the rows whose time drops: an outward write, on operation-top's GO, the exact edited body scanned again; then the board.py note with the PR url and head. qa, ship and pr stay unrecorded in the tool. ETA 25m.
After merge: operation-top reads main's next scheduled run (cron every 4 h) and reopens #6045 if cut-complete is red. ETA 10m.
ETAs: 15+30+49+25+35+63+25+10 = 252m; with the 25% margin 315m. The one-row dispatch ETA (24m) comes from full-level history and is unmeasured; waits for GOs are not counted.

## Proof
GitHub's checks at the exact head plus the two dispatches. Nothing runs locally (C2268). Network reads (all operation-mac, on GO): the `add` label read, dispatch run ids, `gh run download`, the PR's checks.

## Safety items (rule 7)
- regression.py: one changed line, a runner's numbered shard or tree job (:260 text above).
- .loop/regression.tsv: the new row; the seen_red date.
- .loop/regression-relevel.tsv: the line the tool writes.
- .loop/regression-red.tsv: the whole-file rewrite and its -/+ pair (step 4); goal-level, waits for the console.
- The PR-body edit adding "Fixes #6096"; the second toy run is avoided by the non-silent failure branch.
- No existing test, toy, limit or level changes. A build waits for the console's own record on every PENDING above; an automatic plan approval counts for nothing (#5733).

## Search and adopt first (C2249, C2328)
See the goal file's Searched and Adopts lines. This worker has no network, so they could not be checked or linked here (goal-level, waits for operation-top).

## Answers to red-team pass 3 (one per line; "fixed" in this plan, "limit" stated, "goal-level" waits for operation-top)
- B2 -u cannot show the toy's lines: fixed: claim dropped; non-silent failure branch adopted; -u's fate is a PENDING.
- A point 3 side by side: fixed: command above; additions named; C2384 holds.
- A point 1 trace: fixed: :260 per operation-top; :79-81 traced.
- R other cases: limit: only wait_memory is skipped; slots, swap stop, split, ids path stay.
- B7 numbered shards on machines: fixed: the condition is runner-gated (operation-top's text); PENDING above; the row's machine cost is a goal-level limit above.
- A C2379 paraphrase: fixed: quoted reading in Fix; PENDING for the new text.
- R point 2 skip and to-do issue: goal-level (row section).
- R point 4 add not in text: fixed: step 2 and the row section; network reads listed under Proof.
- R point 5 -/+ pair: fixed: step 4.
- R point 6 Touches: fixed: step 4 (owner, subject, before 3(a)); which advances run: qa, ship, pr unrecorded.
- B2 point 7 contradictions: fixed: step 4 commits only known items; the goal file's PR-notes section lists the fix head's sha, not-run list and board note only as items filled in the PR body: goal-level, waits for operation-top (frozen heading).
- B2 steps 6/7 both open the PR: fixed: only step 6 opens it; step 7 names the PR-body edit.
- B3 ETA: fixed: 252m, 315m.
- R stale text (two lines, Lines 14, header, :258): fixed.
- B2 no pass-2 answers: fixed: below.
- R pass-2 1: fixed. 2: fixed, superseded by the new text. 3: goal-level (done 1 shard half). 4: goal-level (OPS-16 now holds under the gated text). 5: correct. 6: fixed; to-do issue goal-level.
- A pass-2 7 quoting: fixed: `'\''` rule. 8 silent on missing PASS line: limit: the PASS grep failure prints nothing; the quiet-row rerun shows the toy's output at a second toy run.
- B2 pass-2 9: fixed (claim dropped). 10: limit. 11 step 2 hold: fixed. 12 add rewriting relevel: fixed: diff check. 13: fixed. 14: fixed. 15: fixed. 16: fixed (artifact check, owners); the 60 s waits sit outside row times: limit, with the stop.
- B4 17: limit: two one-row dispatches (17 jobs each, 15 end at once) and one PR run; no budget figure exists.
- R 18, 19: correct, counts kept. 20 regression-flaky: goal-level (a red PR run fires it; it can write issues). 21: fixed. 22 limits entry stale: goal-level, follow-up needs an owner and an ID. 23 Rule 1 for #6096: goal-level. 24 REG-4 and untested halves: limit: a machine run cannot be proved on GitHub (C2268). 25 Rule 4: limit: red-team pass 4 reads this commit; readers state diff lines read. 26 DEL-19: limit. 27 private scan: fixed: per-commit diffs and R20 sha, steps 3 and 5. 28: Lines fixed; auto-approval and Searched links goal-level.
- A nightly case: fixed: stated without a false estimate. R new row checked: correct. R done 2 green half: fixed: step 5. R done 3's row form: fixed: Gap list in step 6. B2 PENDING vs approval: fixed: Safety items. R route A: fixed: steps 3, 5, 6. R GRD-20: holds.

## Checks (sizing rule, size large)
CHECK: plan-review full 3
CHECK: red-team full 2
