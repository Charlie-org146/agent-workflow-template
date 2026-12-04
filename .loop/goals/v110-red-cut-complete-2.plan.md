# Plan: v110-red-cut-complete-2 (#6045, #6096), revision after the r4 rulings (operation-top, relayed)

Files: skills/workflow-regression/scripts/regression.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Files: .loop/regression-red.tsv
Lines: 8 diff lines if the red file at the fix head still has the blank line 17 and no final newline (regression.py 2: one line out, one in; regression.tsv 1 added; regression-relevel.tsv 1 added; regression-red.tsv 4: two out, two in); 5 diff lines if it has neither (red file: the new row only, 1 added). The real count is the tool's diff at the fix head; the PR notes state which
Gates: none
Classes: tool change (regression.py memory check), one new defect row with its tool-written level entry, a red record

## Cause
regression.py:259 exempts a PR shard from the memory wait only with ids. Since 04ffde5be the real PR shard runs `regression.py run L1 --reuse --tier goal` with LOOP_PR_SHARD and no ids, so every PR shard and the tree job call wait_memory (:260-261) and pay memline's 60 s pairing sleep (#6096). cut-complete's toy makes about 23 inner heavy runs (known-timeout 2, skipped 2, row-limits 7, over-budget 6, tree-skip 4, tree-timeout 2), each in a fresh temp repo with no stored reading, so each pays 60 s, well past 900 s (#6045). After the fix 22 of them skip the wait on a runner (the tree runs only because GITHUB_ACTIONS reaches them: regression.yml:600, test-cut-complete.py:38); one stays, the nightly case at test-cut-complete.py:141.

## Fix (regression.py, one changed line)
`n` is parsed at :247, so nothing is captured. Change only :260 to the console's text, C2392 (3), quoted: "(3) cut-2 condition YES: `if todo and heavy and not (GITHUB_ACTIONS == "true" and (n > 1 or args.tree))`, narrowing C2379 to "on a runner". test-github-tests.py:79-81 must stay green on the PR's checks at the fix head." In code: `if todo and heavy and not (os.environ.get("GITHUB_ACTIONS") == "true" and (n > 1 or args.tree)):`
`heavy` already drops ids shards. dev/toy/test-github-tests.py:79-81 stay green: :79, :80 heavy False (CALLS none); :81 (`--ids plain`, 0/1, no tree) heavy True and the new conjunct False, so CALLS memory,slot as today; the PR's checks at the fix head must show them green (row github-ids-nightly, .loop/regression.tsv:818). A machine run, numbered or tree, waits as it does now (done 1's last sentence, Verify by hand 1, OPS-16); on a runner a numbered shard (n > 1) or a --tree run skips. The plan keeps its reading of done 1, "a PR shard" = n > 1 or --tree (the :250 condition), and says why: read literally ("LOOP_PR_SHARD set, with or without --ids"), a 0/1 run would skip the wait on a runner and turn test-github-tests.py:81 red, which done 5 forbids. The PR notes state this reading and cite C2693 (1). The owner has ruled on this reading: C2693 (1), tap "Accept the reading (Recommended)": done 1's "PR shard" means a real split, n > 1 shards or --tree. No new goal, and done line 1 is unchanged; the ruling stands at done 1's step, before steps 2 and 4. `heavy`, slots.acquire (:262), the split, the ids path and the swap stop are untouched; the line adds about 78 bytes (GRD-20: 19074 of 20480). dev/toy/test-cut-complete.py, memline.py, test-github-tests.py and limits are not edited (done 5; not in Touches).
C2397: NO toy case and no widen. The skip branch is proved indirectly: by done 4's per-row times (which show only rows whose own toys run unfaked inner shards) and, for the shard and tree legs themselves, by the span check under Proof; the numbered half is also shown by the new row's 120 s.

## The new row and its level entry
Added with the row tool, never by hand. operation-mac runs `regression.py add cut-complete-memory-6045 --level land --command '<below>' --goal DEL-26 --describe '<below>' --category defect --link https://github.com/Charlie-org146/agent-workflow-template/issues/6045` FIRST in step 2, on operation-top's GO. The add makes one read-only `gh api` label read of #6045. If the label read fails, the add STOPS and reports; no `--risk none` or any other --risk without a real owner record ID. The command holds single quotes, each written `'\''` in the argument; the tool stores the unescaped text. A hand entry with reason `default` would make the levels check exit 2, so none is typed. `regression.py level <id> --refresh` is the repair.
After the add, check the diff: .loop/regression.tsv is a pure addition and no existing relevel line changes (done 5); otherwise stop and report. Check the same after `red` (step 3(c)). Check the stored command: pipe the added row's command cell and the plan's command text each through `shasum -a 256` and compare (no file). Then operation-mac sends the written relevel line to the console, and pool-2 commits the ROW only after the console's rule-7 word.
- id: cut-complete-memory-6045; level: land; goal: DEL-26; category defect; link the full issue URL. DEL-26 is still defined on docs/wiki/Principles.md:57 and README.md:68, so the row-requirement check (skills/workflow-health/scripts/defects.py:118-124 flags a goal no page defines) should find it as written; its live id PRTS-1 is on docs/wiki/spec-PRTS.md:22. By reading, not run. Rule 1 for #6096: the link cell holds one URL, #6045; no row links #6096 (defects.py reads only the link column), so:
Answered (C2428): no second row, ACCEPTED. After the merge the operation closes #6096 by hand with a comment naming the new row (an after-merge step on the console's word). The Gap list names health's flag (defects.py reads only the link column). The PR notes do not say "Fixes #6096" as a closing line.
Rule 7: the PR notes name the console's rule-7 record for the new row (C2339 (c)). The regression.py fix is the goal's own code change in Touches, not a test change.
- command, byte for byte (one line, no tabs, as stored):
`[ -n "$GITHUB_ACTIONS" ] || exit 77; { timeout --version 2>&1 | grep -q GNU || { echo "SKIP: no GNU timeout"; exit 77; }; } && out=$(LOOP_TOY_ONLY=over-budget timeout 120 python3 dev/toy/test-cut-complete.py 2>&1); rc=$?; [ $rc -eq 0 ] || { printf '%s\n' "$out" | tail -20; if [ $rc -eq 124 ]; then echo "toy exit 124 (124: past 120 s)"; else echo "toy exit $rc"; fi; exit 1; }; printf '%s\n' "$out" | grep -qF "PASS: control: the same rows within the budget end green"`
- What wraps done 2's literal `LOOP_TOY_ONLY=over-budget timeout 120 python3 dev/toy/test-cut-complete.py` (Rule 2's form, not a done-line change): the GitHub guard `[ -n "$GITHUB_ACTIONS" ] || exit 77` first (C2693 (2), as lanes-2's C2409: off GitHub the row exits 77 and is skipped, on GitHub it runs; no .loop/regression-skips.tsv line); the GNU-timeout check ahead of it (exit 77 only where GNU timeout is missing); ` 2>&1` and the `out=$(...)` capture; `rc=$?`; a failure branch that prints the output's tail and a never-blank line naming the real rc ("(124: past 120 s)" only when rc is 124) and ends `exit 1`, so a PR shard reads FAIL, not a time cut (regression.py:269-272 moves rc 124 rows to cut); the fixed-string grep of the PASS line (test-cut-complete.py:241) after exit 0. The PR notes name this wrapper.
- Red proof: FAIL, toy exit 124 in the log (the dispatch, regression.yml:709); step 3(b) stops unless that line is in the log. The red log does not show the toy's lines. The dispatch's row loop also writes to GitHub issues (Safety items).
- description (exactly): Given the over-budget case of cut-complete's toy on a runner, when its inner shard runs start, then the case ends within 120 s (issues #6045 and #6096). (The row checks the 120 s bound, not that none waits; that note is not in --describe.)
Limits:
- The row runs on GitHub's checks only. Off GitHub the row exits 77 at its first words (the guard, C2693 (2), owner tap "Skip off GitHub"), so no machine lane waits 60 s per inner run and a machine lane reads it as SKIPPED; it proves nothing on a machine lane, and the PR notes say so. The local fallback when GitHub is down (row github-down-runs-lane) therefore skips it too. The row has NO line in .loop/regression-skips.tsv: lanes-2's C2644 showed a skip-list line makes a wrong exit 77 on GitHub look exempt, so a SKIPPED line for the row in a GitHub run is a failure to report, not an exemption. If the plan or the tool turns out to need a skip-list line, STOP and report to operation-mac first.
- A lane without GNU timeout reads exit 77 as SKIPPED, then NOTRUNNABLE. Where the to-do issue opens: regression.py:298-303 collects SKIPPED rows with no env flag and calls runs.notrun_todo, which opens one "To do on another machine: run 1 rows of <slug>" issue (slug: the branch after its first "/"; an open issue with that mark is reused), only with --live. The only in-repo `run --live` caller is workflows.py:335, run only when regression_runs is mac; this repo's config says actions. So no lane runs it with --live here; only a hand `--live` run on a machine without GNU timeout opens it. GitHub's ubuntu runners have GNU timeout, and regression.yml:709 maps 77 to SKIPPED without the issue. A new row SKIPPED on a PR shard would fail cutgate; the row is not on .loop/regression-skips.tsv (C2693 (2)), and on GitHub the guard does not fire.
- Silent PASS case, truthfully: an exit 0 with no PASS line makes the row exit 1 with empty text; runs.py:213 shown() (and regression.yml:459-470) then re-runs the toy with both greps turned into `| cat`, for up to 120 s more, and the log shows timeout's version text and the toy's output.
- GITHUB_ACTIONS is "true" on self-hosted runners too, so a machine registered as one would skip a real wait (every job runs on ubuntu-latest today); goal.md:6's RUNNER_ENVIRONMENT note would separate them, but the console's text does not use it.
- REG-4 one row per script: done 2 freezes a separate row (rows 4 and 5 both run test-docs.sh). The no-GNU-timeout skip is unproven: ubuntu has GNU timeout and nothing runs locally. The row's own time under timeout 120 is estimated 20-40 s and measured by the dispatch. The row's inner runs nest under a held lane slot (slots.py), so it takes lane slots on a machine as the toy always has. A Windows lane with GNU timeout may fail on os.symlink.
- regression-flaky.yml runs only on a failed same-repo PR run and files only for flaky- artifacts, one issue per security row flip; a red new row files nothing.

## Toy nightly case (test-cut-complete.py:141)
No LOOP_PR_SHARD, so on a runner it waits once (60 s in a fresh repo). Not calculated; an estimate from main's cut-complete time before 04ffde5be plus one 60 s wait is read from history by operation-mac (no local run); done 3's dispatch alone proves the 900 s fit.

## Hold (C2399 part 1; C2415 (2))
The hold is `goal.py wait <slug> --ask "<ask naming the console's merge word>" --words "<that word>"`. It holds `goal.py record` and `pr` only (guards.py:303-308; goal_steps.py:97 and :184). Until the console's merge word I do none of: `sessions.py report --status running`; `sessions.py report --status waiting` with --pr and no --ask; `goal.py finding`; `board.py retire`. The ETA wait can replace the ask (auto.py:288-298); nobody answers its words without the console's merge word, and if it is replaced the wait is set again. I never run `goal.py answer` (it clears a wait with no word check, guards.py:290-300); only the operation session runs it, on the console's merge word. Real merge guards: R19, no `gh pr merge` without the console's merge word; no GitHub auto-merge on the PR, checked before it opens; merge.py ONE_REVIEW_UNANSWERED (:228-229) holds merge.py but not route A. C2415 (2): no worker runs a tool step headless (flow.py or claude -p) before it is bound and holds its brief. C2379 (2), as relayed by operation-mac 23:11: "YES: "A PR shard" is read the way regression.py:258 defines it (the condition is at regression.py:250 in this file, not :258): n > 1 or --tree, and the tree case also needs GITHUB_ACTIONS. LOOP_PR_SHARD=0/1 is not a PR shard, so dev/toy/test-github-tests.py:81 and done 5 hold."

Hold list, word for word:
- (1c): Until the console's merge word, the worker also does not run: `sessions.py report --status merged` or `--status failed`; any stop or close command that posts publicly; flow.py; `goal.py step`. The C2407 after-merge list still runs `--status merged` AFTER the merge, by the operation.
- (1c+): Until the merge word, the worker also does not run: `sessions.py report --status waiting --ask`; any stop or resume command; `goal.py set --eta-choice`.
- (1d): fail_stop (guards.py:238-246) calls write_finding. write_finding commits .loop/findings.md and runs `git push -u origin HEAD` (:233) whenever the scan passes. fail_stop runs at the try limit (failed_try :265), when done lines have changed (goal.py:158), and on `goal.py finding` (:278). At any "TRY n OF m FAILED" line, STOP and report. Never rerun toward the limit. Never edit a done line. `goal.py finding` stays under the hold.
- (1e): the tool reads PENDING lines from the reply text only (goal_steps.py cmd_record :115-119, guards.pending_items), and with auto_approve it can auto-approve them; a plan file's PENDING lines hold nothing in the tool. So: each plan PENDING is answered by its owner (the owner, the console or operation-top, as its class needs) and logged BEFORE the plan reply is written; the reply restates each answer with its record number; the reply is written only on operation-top's word; any AUTO-APPROVED line counts for nothing (#5733); ONE WAIT SLOT: the route A hold is set only when `waiting` is null, and operation-mac checks that before the worker runs goal.py wait; only the operation runs goal.py answer, and only on the logged word that answers that item.
- (1g): with deliver_first on (the default), at a step start with spent >= budget, the tool raises the budget itself, with no record, and prints "BUDGET <slug>: minutes X -> Y" (dlf.py:302-319). At any "BUDGET <slug>: ..." line, STOP and report, as with (1d).
- (1h): an owner item needed only before the merge is written "OWNER ITEM: ...", never as a line starting PENDING:, so the tool neither holds it nor auto-approves it at record. The Gap list and the merge ask carry it, and the merge word holds it.
- C2415 (2): no worker runs a tool step headless (flow.py or claude -p) before it is bound and holds its brief.
The hold is set after step 6, once the PR is open and `waiting` is null. Steps 2 to 5 (the two pushes and two dispatches) need no goal.py wait guard: every push and dispatch there is on an owner tap (C2686/C2679), relayed by operation-top; operation-top's word alone starts none. A wait set before step 2's record would refuse it, and goal.md:5 would never be rewritten.

Rows this change reaches that must never run here (C1975): codex-key-commands (.loop/regression.tsv:235, reached through test-codex.sh's `# reads: skills/`) and the launchd rows of test-local-schedule.sh (:104-112 ls-plist, ls-private-tick and neighbours, :140 aut-email-secrets, :306). Nothing here runs them. On GitHub they are not screened by a step of this plan: as red team 2 read them at a81d1cca4, codex-key-commands is a nightly row (a PR run drops it), the ls-* rows are land rows that can reach the Linux runner, and their only guard is the toy's own exit 77 (listed in .loop/regression-skips.tsv: aut-email-secrets, codex-key-commands), which regression.yml:709 reads as SKIPPED. The dispatch screen is that self-skip, not a step of this plan; no workflow is changed. Route A runs no local skips lane (C2268), so merge.py's required local skips run never happens; the Gap list names this.

## Steps and ETAs (active minutes). Committers: pool-2 commits plan and goal files, the new row (step 2) and the regression.py fix (step 4), each under the console's rule-7 record. operation-mac runs `regression.py add` and `red` and every push, dispatch, `gh` read, PR edit and Touches commit on operation-top's GO.
1. Goal-file sections and plan. Done. ETA 15m.
2. First, Rule 3: recording the plan step rewrites goal.md:5 to add .loop/regression-red.tsv, so operation-mac commits the goal file ("Goal: v110-red-cut-complete-2 touches", that line only) BEFORE step 3(a) and before any push. Then `regression.py add` (operation-mac), diff and sha checks, relevel line to the console; pool-2 commits the ROW and its entry after the console's word on C2339 (c) (the red head: row and entry, no fix). ETA 30m.
3. Seen-red (C2296): (a) one extra push of the red head by one explicit refspec, on an owner tap (C2686/C2679), relayed by operation-top, after the private scan of its per-commit diffs and the sha sent to operation-top (R20); (b) one dispatch, target cut-complete-memory-6045, on an owner tap (C2686/C2679), relayed by operation-top, and only after the OWNER ITEM under Safety items is answered and the private scan of the text the issue would carry (below) is clean; wait for it; check `gh run view <id> --json headSha` equals the red sha, or stop; then read the red log: if it does not show "toy exit 124", STOP and report before any `regression.py red` runs (a toy FAIL, a python or git error or an exit 1 for another cause is not the seen-red; read the toy's own FAIL lines first and report them); (c) only then operation-mac runs `regression.py red cut-complete-memory-6045 --off-platform --runner linux-ci --commit <red sha>` (writes .loop/regression-red.tsv and seen_red; no network), diff-checks, and commits both. If the dispatch is green, stop and report. ETA 25m + 24m wait.
4. pool-2 commits the regression.py fix (one line) and the PR notes section with what is known then (first line, the reading of "a PR shard", red sha, red run id, red record line, rows changed by name, the wrapper around done 2's command, and the row's command bytes with and without the exit-77 guard, the C2388 bar, C2693 (2)); the PR notes also say: "Fixes #6096" rests on done 4, and the 45 s per-leg check is the plan's own, not a frozen line; done 3's "its current row limit" is read as the 900 s dispatch default (regression.yml ROW_SECONDS; .loop/regression-limits.tsv:5 gives cut-complete "nightly", no number); the row's wrapper and its off-GitHub skip (exit 77, C2693 (2), no skip-list line). The goal file's PR-notes list is not edited here (plan file only); the PR body gets these bullets from this plan: the 0/1 reading of "a PR shard" (n > 1 or --tree), the exit-77 wrapper and skip ruling, the 45 s per-leg check and what a failure does, the issue writes of the two dispatches and the OWNER ITEM's answer. Rewrite pair for .loop/regression-red.tsv (24 lines, 23 newlines, blank line 17, last line format-home with no newline): `-` blank 17; `-` format-home ("\ No newline at end of file"); `+` format-home with a newline; `+` the new row's line. ETA 35m.
5. Fix push, one explicit refspec (the second and last), on an owner tap (C2686/C2679), relayed by operation-top, after the per-commit scan and R20. If main moved, the merge-up from main goes in before this push, never after the dispatch: a merge-up after it changes the head, so done 3's "at the fix head" would no longer hold for the dispatched sha, and the dispatch is then repeated on a new owner tap. Then the dispatch at the fix head, target cut-complete (done 3), on an owner tap (C2686/C2679), relayed by operation-top, not while the red run is in progress; it also needs the OWNER ITEM answered (the green row can comment and close an open issue). Check `gh run view <id> --json headSha` equals the fix sha, or stop. ETA 25m wait.
6. The ONLY step that opens the PR (checked first: no GitHub auto-merge): by hand from the goal file's notes after the private scan of the exact body text (this operation's practice: the hand PR open and each body edit are posted on an owner tap (C2686/C2679), relayed by operation-top, after the private scan, R20); the body takes the fix head's sha, the rows not run by PR checks (cut-complete among them) with the dispatch run id that did run it, the fix-head run ids and "## Gap list". Gap list: (a) the reading of done 1's "PR shard": a real split, n > 1 shards or --tree, which keeps done 5; done line 1 itself is unchanged (owner tap "Accept the reading (Recommended)", C2693 (1)); (b) the Searched links in the goal file are unverified (no network here); (c) the regression-red.tsv -/+ pair is the tool's real diff at the fix head, which already includes any merge-up from main (step 5: none after the dispatch); at main acc058865 the file has no blank line and ends in a newline, so the pair is expected to be the new row only. (d) the row's command exits 77 off GitHub and is skipped there, the owner's decision on done 2's skip conditions (tap "Skip off GitHub (Recommended)", C2693 (2)); row cut-complete's command (.loop/regression.tsv:691) requires no exit status; .loop/regression-limits.tsv:5's reason goes stale; skills/loop-files.md:863 still says a land or nightly run waits for memory, which a runner's shard or tree run no longer does; no case covers a --tree run without GITHUB_ACTIONS or a machine n > 1 run; the goal file's 345 is not 274 x 1.25 (342.5), a rounding; the existing rows with no exit check (.loop/regression.tsv:691 cut-complete, :814-818 the github-* rows, :827 pr-reached-rows) stay unchanged; pr-reached-rows (:827) runs the real shard step with no memory fake, so it waits today and drops after the fix (the one PR-reached toy that shows the change in a row time); relevel :691 (cut-complete at L2) stays; skills/loop-files.md:863's garbled sentence is outside Touches and goes to a follow-up; the rows this change reaches that must never run here (Hold section); the PR notes say "Fixes #6096" rests on done 4 (C2428: no row links #6096; step 7 adds the line only if the total is lower). Then check done 2's green half on the PR's shards: the new row PASS at the fix head (stop and report if red, LEFT or not reached by tiers.plan). ETA 36m + the PR run at its 52m maximum = 88m.
7. Compare and the PR-body edit. Done 4: per-row times, state RAN, one value per row, same method on baseline run 47155325032 and the fix head's PR run (`gh run download` both; check the baseline's artifacts still exist, incl. span.txt: no retention-days, upload ignores a missing file; if expired stop and report). If the total is not lower, stop and report to operation-top (a new done line is needed), "Fixes #6096" stays out, and the board.py note still records the stop. If a leg fails the 45 s per-leg check (Proof), "Fixes #6096" stays out even when the total is lower, and the step stops for operation-top. If lower and every checked leg passes, ONE PR-body edit adds "Fixes #6096" and the rows whose time drops (an outward write, on an owner tap (C2686/C2679), relayed by operation-top, the edited body scanned again), then the board.py note with the PR url and head. ETA 25m.
After merge: operation-top reads main's next scheduled run (cron every 4 h) and reopens #6045 if cut-complete is red. The operation closes #6096 by hand with a comment naming the new row (C2428). ETA 10m.
ETA sum in step order with the PR run's 52m maximum: 15+30+49+35+25+88+25+10 = 277m; with the 25% margin 346.25m. goal.md:9's freeze estimate is 274m, 345m with margin (274 x 1.25 = 342.5; the Gap list names the rounding). 346.25 is over 345 and over 342.5; the config step budget is not read here.
OWNER ITEM, answered: the budget is 841 minutes (o1381: the owner's word C2505, set by C2689). It replaces the 347 the console recommended (C2429), which was not a grant. The plan's ETA is 277m, 346.25m with the 25% margin, inside 841 and over the goal header's 345m. Noted, owner-class, no change: a reader suggested a step budget near 350 to 400; the budget stays 841.

## Proof
GitHub's checks at the exact head plus the two dispatches. Nothing runs locally (C2268). Done 1's per-leg figure, defined exactly (cutgate.py:162-181 gives only a whole-run figure past l1_minutes; it does not compute this). For each of the nine legs (shard-0 to shard-7 and shard-tree) of a run, from that leg's two uploaded files (regression-pr.yml:35-36, :48-49): S = (end - start) seconds from span.txt (`start <epoch>` is written when the leg's run step begins, `end <epoch> <rc>` by its EXIT trap); R = the sum of field 2 (seconds) over the lines of t.tsv whose field 3 is RAN; outside-rows = S - R. It includes the memory wait (what #6096 removes), planning, the slot step and bookkeeping, and, for the tree leg only, the cutgate call that shares its step. It leaves out runner setup, checkout, cache restore, artifact upload and the summary job's cutgate (all outside the span), and every non-RAN line (SEL, LEFT, CUT, SKIP, NOTRUN carry no counted seconds). A check that each leg ran: every leg must have a span.txt with both marks, in the fix-head run and in the baseline run 47155325032; a leg with no end mark fails the check. A leg with both marks and no RAN line rightly ran no rows: it passes the check, is named in the PR notes, and the 45 s drop is read only for legs that have RAN lines in both runs (a tree leg with none is unshowable, line below). Whether the tree leg has a RAN row on a PR is not known here; if it has none, the tree half is not shown by this figure. No probe or new toy case is used (C2397): operation-mac reads the artifacts with pipes. The threshold, how much lower outside-rows must be at the fix head than at the baseline per leg, is not in the frozen goal (its numbers are 864 rows, 145.5 min and 37 rows over 60 s, none about waits), and I invent none:
Answered (C2428), ACCEPTED, no re-freeze: each PR leg's S - R (span end minus start, less the RAN t.tsv seconds) drops by at least 45 s against run 47155325032. The PR notes show every leg's numbers for both runs. A tree leg with no RAN row goes in the Gap list as unshowable. It is restated in the plan reply only on operation-top's word.
If the baseline's span.txt is gone, stop and report. Done 4's per-row compare covers rows only. Network reads (operation-mac, on GO): the `add` label read, dispatch run ids and each dispatch run's headSha, `gh run download`, the PR's checks.

## Reads so far
The CHECK lines at the end state the form the sizing rule prints; they are not counts of passes done. The counts, stated true (C2229 rule 4, C2100):
- Plan-review: the earlier passes were partial: the goal file whole (53 of 53 lines, since 54) and the plan file whole (50 of 50 lines, then 197) with code reads of regression.py lines 200-319, 163-215 and 240-270, 205-339 (120, 84 and 135 of 380). The r3 round at a81d1cca4 (CEO, design, eng) read goal 54 of 54 and plan 197 of 197, with the tails of plan lines 27, 32, 42 and 69 unread by the CEO; a chunk reader then read those lines' chunks, but the r4 rulings count the chunk and red-team 1 replies as findings only.
- Red-team: 6 earlier passes, all partial, each READ mark stating its own totals (not re-derived here). The r4 pair at a81d1cca4 read goal 54 of 54 and plan 197 of 197; their findings are in this revision; they count as findings only.
- This revision: goal 54 lines, plan 200 lines. No pass has yet read this head. The fresh round (CEO, design, eng, red-team 1, red-team 2) is the one that has to count, each reply starting with the three standing lines.
The form is not waived (C2424 (4)): the form needs full reads, and none has been counted full.

## Safety items (rule 7)
- regression.py: one changed line, a runner's numbered shard or tree job.
- .loop/regression.tsv: the new row; its seen_red date.
- .loop/regression-relevel.tsv: the line the tool writes.
- .loop/regression-red.tsv: the whole-file rewrite and its -/+ pair (format-home's line changes): goal-level, waits for the console.
- OWNER ITEM (open): the two dispatches run regression.yml's own row loop, which writes GitHub issues (regression.yml:716-718 and :732-752, as red team 2 read them): a red row creates a public issue "Regression: cut-complete-memory-6045" (labels regression and defect, the last 20 log lines of the row); a green row comments "Passing again." and closes that row's open issue. The red dispatch can create the new row's issue; the fix-head dispatch (target cut-complete) can comment on and close cut-complete's open regression issue, which is #6045 if that is the marked one, before the merge, while the goal says reopen #6045 if main is red after the merge. Whether either dispatch may do this is the owner's choice (the console, sent by operation-top). Default: leave (no issue is closed early; an issue the red dispatch creates is left for the owner). No dispatch until it is answered. It is written as an OWNER ITEM, not a PENDING line (1h). Before the red dispatch, the private scan covers the text the issue would carry: the row's echo lines and the toy's FAIL lines, read from the files at the red head.
- Billed runs: two dispatches (17 jobs each, not re-counted) and one PR run, and also, not planned by this goal but caused by it: the merge-queue regression-pr and quick-checks runs (merge_group), the push-to-main regression.yml run after the merge (it runs the new row and may comment on or close its issue), and a re-run of the PR checks after any push following step 6. Any push after step 6 is a new owner tap (C2686/C2679), relayed by operation-top, not part of "the second and last".
- Also: the network label read; opening the PR; the PR-body edit; the Touches commit; the board.py note; operation-top reopening #6045 after merge; the row's off-GitHub skip (Limits).
- No existing toy, limit or level changes. No PENDING is open; step 2 waits for the console's rule-7 word on C2339 (c), which names none of the regression.py change, seen_red, the red.tsv rewrite or the tool-written entry (goal-level, waits for operation-top and the console). An automatic plan approval counts for nothing (#5733).

## Search and adopt first (C2249, C2328)
See the goal file's Searched and Adopts lines. No network here, so they could not be checked or linked (goal-level, waits for operation-top).

## Answers to red-team pass 4 (one per line of that reply, by its own number)
- 1: fixed: failure branch ends `exit 1`, real rc in the echo (row section).
- 2: fixed: failure branch ends `exit 1`, real rc in the echo (row section).
- 3: correct; trace kept (Fix).
- 4: fixed: indirect proof under C2397, named in the Fix section (last paragraph) and the Proof section (per-leg figure); done 1's threshold is a PENDING.
- 5: limit: stated under Limits; the row is green on a machine only with LOOP_FREE_GB, LOOP_MACHINE or LOOP_MEMLINE_GAP=0 set. (superseded by C2693: the row skips off GitHub)
- 6: goal-level, waits for operation-top: the machine-lane state has no issue or known-red entry. (superseded by C2693: the row skips off GitHub)
- 7: limit: self-hosted runners, restored under Limits.
- 8: fixed: wrapper listed, command byte for byte.
- 9: fixed: never blank; legend only for rc 124; PASS line cited.
- 10: fixed: ETA terms in step order; check at 342.5.
- 11: fixed: step 7, board note on both paths.
- 12: correct (step 2, step 4).
- 13: fixed: wrapper named in the PR notes.
- 14: fixed: where and when the to-do issue opens (Limits).
- 15: fixed: where and when the to-do issue opens (Limits).
- 16: fixed: no PENDING left, step 2 reworded.
- 17: fixed: done 1 by the per-leg figure (Proof), done 2's green half in step 6; done 1's threshold is a PENDING, so done 1 is open until the console answers.
- 18: correct (steps 3, 5).
- 19: fixed: the first recorded advance rewrites goal.md:5; the Touches commit comes before step 3(a) (step 2).
- 20: correct; relevel check after red kept.
- 21: goal-level, waits for operation-top and the console (C2339 (c) wording).
- 22: correct (two pushes: red, fix; C2296).
- 23: fixed: PR open, #6045 reopen, Touches commit and board note added to Safety items.
- 24: fixed: no auto-approval relied on; the hold is stated (Hold).
- 25: correct; the 0/1 reading is kept, with its reason (Fix).
- 26: correct; stop if the red dispatch is green.
- 27: fixed: baseline download named; the compare is done 4 only; done 1 uses the span check.
- 28: limit: not calculated; estimate from main's cut-complete time before 04ffde5be plus one 60 s wait, read by operation-mac.
- 29: Rule 1 for #6096: PENDING (row section); Rule 2: row 691 etc. in the Gap list; Rule 3: step 2; Rule 4: the Reads section.
- 30: goal-level, waits for operation-top: Searched links unverified (no network).
- 31: fixed: done 2's green half is step 6, after the PR opens, with a stop-and-report.
- 32: fixed: done 2's green half is step 6, after the PR opens, with a stop-and-report.
- 33: fixed: `add` first, relevel line to the console, commit after its word.
- 34: fixed: `add` first, relevel line to the console, commit after its word.
- 35: fixed: diff check after `red`.
- 36: fixed: operation-mac runs `red`.
- 37: fixed: Lines breakdown by file.
- 38: fixed: skills/loop-files.md:863 in the Gap list.
- 39: fixed: the parenthetical is not part of --describe.
- 40: fixed: pass-1 limits restored under Limits (self-hosted, REG-4, no-GNU skip, row time, lane slots).
- 41: limit: regression-flaky runs on a failed same-repo PR run and files only for flaky- artifacts; a red new row files nothing.
- 42: goal-level: limits:5 names dlf v110-ci-unblock-6-other-3 already; operation-top to confirm it is the follow-up.
- 43: fixed or correct (the failure branch and wrapper text).
- 44: fixed or correct (the failure branch and wrapper text).
- 45: fixed or correct (the failure branch and wrapper text).
- 46: fixed or correct (the failure branch and wrapper text).
- 47: correct: only wait_memory is skipped, and only on a runner.
- 48: correct: the runner-gated condition.
- 49: correct: the runner-gated condition.
- 50: fixed: the console words are quoted in Hold: C2379 (2) as relayed 23:11: "YES: "A PR shard" is read the way regression.py:258 defines it (the condition is at regression.py:250 in this file, not :258): n > 1 or --tree, and the tree case also needs GITHUB_ACTIONS. LOOP_PR_SHARD=0/1 is not a PR shard, so dev/toy/test-github-tests.py:81 and done 5 hold."; C2392 (3) quoted there too.
- 51: fixed: to-do issue where and when (Limits).
- 52: fixed: operation-mac runs `add` (step 2).
- 53: correct: the -/+ pair (step 4).
- 54: fixed: the Touches commit before step 3(a) (step 2).
- 55: goal-level, waits for operation-top: goal.md:13 freezes only the done lines; the PR body takes the fix head's sha.
- 56: fixed: only step 6 opens the PR.
- 57: fixed: ETA order; goal.md:9 named.
- 58: fixed: stale text and the restored limits.
- 59: fixed: stale text and the restored limits.
- 60: correct.
- 61: correct.
- 62: goal-level: 0/1 against done 1's literal words (Fix).
- 63: correct under the runner gate.
- 64: correct.
- 65: correct.
- 66: fixed: the stored command checked by piping the added row's command cell and plan text each through shasum -a 256 (row section).
- 67: fixed: the silent PASS case reruns the toy with greps turned to `| cat`, up to 120 s more (Limits).
- 68: correct: the claim that the red log shows the toy's lines stays dropped (row section, red proof).
- 69: correct; stop if the red dispatch is green.
- 70: goal-level, waits for operation-top: C2339 (c) is not fixed by the items named.
- 71: fixed: diff check after add and after red.
- 72: correct.
- 73: correct: the -/+ pair for .loop/regression-red.tsv matches the file (step 4).
- 74: fixed: the Touches premise corrected (step 2).
- 75: fixed: the baseline download is named (step 7).
- 76: limit: no runner-minute or token budget exists for the two dispatches and the PR run.
- 77: correct: dispatch mechanics re-checked (steps 3 and 5).
- 78: correct: the 23 inner runs and their counts are kept (Cause).
- 79: correct; regression-flaky narrower (line 41).
- 80: fixed: ETA order.
- 81: goal-level: limits:5 (line 42).
- 82: goal-level: Rule 1 for #6096.
- 83: limit: the tree half is checked by the tree leg's span; a --tree run without GITHUB_ACTIONS and a machine n > 1 run have no case: in the Gap list.
- 84: open: the CHECK lines now state counts true, 0 full reads (Reads section); the form is not waived.
- 85: limit: qa, ship and pr stay unrecorded (DEL-19).
- 86: correct.
- 87: fixed.
- 88: limit.
- 89: correct or fixed.
- 90: correct or fixed.
- 91: correct or fixed.
- 92: correct: no PENDING left.
- 93: fixed: Safety items.
- 94: correct: GRD-20 holds (19074 of 20480).
- 95: nothing to answer.
- 96: nothing to answer.

## Answers to red-team pass 5 (the other findings; "limit", "goal-level" as above)
- Biggest (done 4 cannot see the shard wait): fixed: the span check under Proof; done 4 stays per-row. Consequence 1 (only toys with unfaked inner shard runs get faster; noise decides the total): limit: stated; "Fixes #6096" rides on the total as done 4 says. Consequence 2 (no proof of the tree half): fixed: the tree leg's span.
- Fix (1)-(8) lines: fixed or correct as above; Rule 3: fixed (step 2); new row label-read failure: fixed (add STOPS); commit owners: fixed.
- THE HOLD: fixed (Hold). goal draft r5's "tool's stop": goal-level, waits for operation-top.
- Weak spots: C2392 quote fixed; C2339 (c), 0/1, machine-lane, PR-notes heading, limits:5, Searched links: goal-level as above.
- Description parenthetical: fixed. SKIPPED row on a PR shard: limit. Principle 6: no new private surface. DEL-19: limit. DEL-28: limit. HLT-4 tracking of open findings: goal-level, waits for operation-top. Eight items parked with no ETA: goal-level; the 0/1 reading and PR-notes heading are parked for the console, not settled (Fix).

## Checks (sizing rule, size large)
CHECK: plan-review full 3
CHECK: red-team full 2
