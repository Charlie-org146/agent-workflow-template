# Plan: v110-wiki-mail-path-cleanup

- Searched (C2249): at 7afdc881b the home-folder form of the mail settings path appears in the Health runbook's Output field in two files only among published pages and fixtures: dev/toy/fixtures/Health.md:23 and docs/wiki/How-to-use-Health.md:134 (a byte copy, health-2 done line 2). Each file has one more `.workflow-loop` line (fixture :20, guide :131): the launch agent label `com.workflow-loop.schedule`, a name, not a path; it stays. Other hits are code, references or old goal files (notify.py:16, commands.md, CHANGELOG.md:1087, .loop/goals/*), not published wiki pages; not in this goal. Readers: dev/toy/test-runbook.sh:142-143 reads the fixture; row health-round-runbook-guide compares the guide's block to the fixture.
- Adopts: the schedule-home form already used by the code and plans (`$LOOP_SCHEDULE_HOME/mail.env`, notify.py:16; `<schedule home>/mail.env`, local-schedule.plan.md:86).

## Not in this goal

- The path in code, references, CHANGELOG or old goal files.
- Any wiki.py or docs.py publish, merge.py merge (C2743 holds until this merges and the owner lifts it).
- Any run of a real Codex (C1975); nothing runs locally.

## Rules every step keeps

- Workers post nothing public (C2221); issue, pushes and PR open on operation-top's GO after per-commit and net scans (C2770).
- No hook bypass, no amend, rebase or reset. Merge by hand: gh pr ready + gh pr merge --merge --match-head-commit.

## Steps

Order of work, one commit per step, nothing pushed without a relayed GO:

1. Red head: add row runbook-no-home-path with `regression.py add` only (the build reads its source for the add flags first; no hand edit of regression.tsv, regression-relevel.tsv or regression-red.tsv): `--level land --category defect --link https://github.com/Charlie-org146/agent-workflow-template/issues/6104 --goal v110-wiki-mail-path-cleanup:3 --describe ...`. The issue exists first (opened on operation-top's GO), so the link is real. The relevel line comes from the tool (neighbours read L1 none); if add leaves it unwritten, `regression.py level`/`relevel` writes it. Command: `grep -nF -- '<pattern>' <the two files> | cut -d: -f1,2`, with the exit code inverted (a match fails the row and prints file:line only; no match passes; a missing file (grep exit 2) also fails). The pattern is built from two pieces so the row text does not itself hold the home-path literal (leak scans). The row is not edited after its red record, so seen_red carries over. This head has the row and not the fix.
2. Seen red (C2296): on a relayed GO, push the red head and dispatch regression.yml with target runbook-no-home-path; then `regression.py red runbook-no-home-path --off-platform --runner linux-ci --commit <red sha>` (writes .loop/regression-red.tsv; tool only).
3. Fix: in the Output field of dev/toy/fixtures/Health.md:23 and docs/wiki/How-to-use-Health.md:134, replace `~/.workflow-loop/schedule/mail.env` with `<schedule home>/mail.env` (`LOOP_SCHEDULE_HOME`); change no other byte. The two files stay byte copies of each other (row health-round-runbook-guide unchanged). Verify with `git diff` that each file has exactly one changed line, and that the two new Output lines are identical (diff of the two lines). Replacement text is exactly `<schedule home>/mail.env` (the `LOOP_SCHEDULE_HOME` words in done line 1 name the variable and are not inserted), raw as in done line 1; the build checks the wiki lint accepts the angle brackets, else asks the owner. The comment at dev/toy/test-runbook.sh:140 (byte copy of an old page) is a comment only and stays.
3a. Build checks before step 3's commit: (i) `$LOOP_SCHEDULE_HOME` is the schedule folder itself, so `<schedule home>/mail.env` equals the old `.../schedule/mail.env` (read notify.py:16); if not, stop and report. (ii) `git diff --numstat` shows 1 added and 1 removed line per file, and `git diff --word-diff` shows only the path token changed. (iii) test-runbook.sh:142-143 and the toy do not grep the old text. (iv) the red record (`regression.py red ... --off-platform`) rewrites the row's seen_red cell and appends one line to regression-red.tsv, in its own commit R. The red sha is the exact head the red run used: 1a95d14bd (full sha 1a95d14bd30f9fb9bb43830f565ce5f6007b050b), run 47486960090; pass the full sha to `--commit` only after `git cat-file -e <sha>^{commit}` passes (the date the tool writes is UTC). The `R..<fix head>` half of this check runs AFTER the fix commit; the first half runs right after R. At build, the tsv diffs are read IN FULL (C2855), not sampled. Measure from R, not from the red sha: `git diff <red sha>..R` shows exactly one changed cell (seen_red, the 5th) on the row's line in .loop/regression.tsv and exactly one added line in .loop/regression-red.tsv; `git diff R..<fix head> -- .loop/regression.tsv .loop/regression-relevel.tsv .loop/regression-red.tsv` is empty. The relevel line is already in the red head, so against the red sha its diff is zero lines (one added line only against main).
3e. PR-head check: `git diff origin/main...HEAD --stat` lists exactly these 7 paths and no other: dev/toy/fixtures/Health.md, docs/wiki/How-to-use-Health.md, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv, .loop/goals/v110-wiki-mail-path-cleanup.md, .loop/goals/v110-wiki-mail-path-cleanup.plan.md; the two pages at one changed line each. goal.py pr runs fit_budget.regen, which runs `wiki.py prepare --commit` and can commit wiki or README changes outside the one-line edit. The PR is NOT opened with goal.py pr (console C2851, bar-class). It is opened BY HAND with `gh pr create --body-file <file>` only after the console's scan of the exact head. If the PR could only be opened through goal.py pr, STOP and report to operation-top before it runs. The wiki hold (C2743) stands; no wiki.py or docs.py publish.
3f. Reading of done line 1, fixed here: `<schedule home>` means the folder named by `LOOP_SCHEDULE_HOME`; the parenthetical in done line 1 names that variable and is not inserted text. The inserted text is exactly `<schedule home>/mail.env`.
3g. Provenance comments: dev/toy/fixture.py header (lines 4-5, cmp against e2fa360a9) and dev/toy/test-runbook.sh comment (lines 141-142) say the fixture is a byte copy of the old page. They become false for Health after step 3. Editing them would change test files (done line 4), so they are left as they are and listed in the PR gap list.
3b. Row shape: follow the existing `{ ...; } || { ...; false; }` rows: `out=$(grep -nF -- '<pattern>' A B 2>&1); rc=$?`, then branch on rc: 0 fails the row and prints `file:line` (cut) only; 1 passes; 2 (missing file) fails. Step 1 is blocked until the issue URL exists (opened on operation-top's GO); if add refuses the link, stop and report, no hand edit.
3c. Step 2 check: the dispatched run's head sha equals the red sha and the failure is from this row only; the run id goes in the PR notes.
3d. After merge, operation-top watches main's first regression.yml push run; a red run means a new goal, not an edit here. No workflow in the repo publishes the wiki on merge (the build greps .github/workflows for wiki and records it).
4. GitHub's checks at the fix head; after merge, main's first regression.yml push run is green for the new row. Nothing lifts C2743 by itself.

Not touched: code, references, CHANGELOG, old goal files, any other row, any limit or level.

Files: dev/toy/fixtures/Health.md
Files: docs/wiki/How-to-use-Health.md
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Files: .loop/regression-red.tsv
Lines: 8
Gates: none
Classes: new test row (runbook-no-home-path, defect); no existing test changes
5. Merge (not before a relayed console GO): first `gh pr view --json mergeable,mergeStateStatus,autoMergeRequest,mergeQueueEntry,headRefOid` must show MERGEABLE, no auto-merge, no merge-queue entry, and a head equal to the scanned sha; then `gh pr merge --merge --match-head-commit <sha>`. Skip `gh pr ready` if the PR is already ready. Merge only on a relayed console GO.
6. PR body: `gh pr create --body-file <file>` where the file is built from the PR notes with the process chatter trimmed out (the readers' shas, "top's ruling" and the like); the console scans the body together with the head. The PR body file goes to the console for a scan BEFORE gh pr create (C2855).
7. Commits name explicit paths (`git add <path>`, `git commit <paths>`), never -a or -A; .loop/queue.md stays out.

## PR notes

- Gap list: --not-in was dropped after the tool refused --in/--not-in without both; the goal froze without r2's Not-in, Searched and Adopts, which the plan carries (C2824).
- rt2's reply names no sha; its head (fdbb90eab) is inferred from timing and git status (top's ruling).
- rt2's nits: the plan's `Lines: 8` does not obviously match the steps; `regression-relevel.tsv` and `regression-red.tsv` also change (tool-written, in Touches) against "no other test or row changes"; "raw as in done line 1" in step 3 is slightly redundant.

- Gap (byte-copy guard): row health-round-runbook-guide reads only the guide's Steps line, never the fixture; nothing executable proves the two Output lines stay identical. Only step 3's line diff does. No guard is added (done line 4).
- Gap (Searched scope): the "two files only" claim holds for the mail settings path; other published pages still hold a home-folder `.workflow-loop` path (Delivery, Monitoring, Operation, Setup, Roadmap). The new row covers the two Health files only. If the C2743 hold means any home path in the wiki, this goal does not lift it.
- Gap (pre-push chain): whether a pre-push hook that runs land rows refuses the red head (the new row fails by design before the fix) is unverified; hooks were not read and none is bypassed. If a push is refused, STOP and report.
- Gap (docs.py check): the plan runs no docs.py check on the edited pair; the guide and fixture carry a stamp marker (`kept fast-3min@...`) that may ask for a restamp (a second changed line). The build runs docs.py check on the pair before the fix commit and stops on a restamp request.
- Gap (comments): the fixture.py and test-runbook.sh provenance comments (see 3g) become false for Health and stay.
- Gap (red record): the red record changes the new row's seen_red cell and adds one regression-red.tsv line, against done line 4's "no other test or row changes"; both files are tool-written and in Touches; step 3a(iv) bounds it.
- Gap (Lines): `Lines: 8` does not match the steps.
- Gap (defect add): `regression.py add` for a defect row reads the issue labels with gh api; a failed read refuses without --risk. Matters only on a re-add.
- Gap (literal in goal and plan): the goal and plan files hold the home-path literal themselves; the console's scan of the head covers them.
- Gap (merge): a by-hand merge skips merge.py's pre-checks and the run record; step 5's pr view check stands in.
- Gap (depth, C2855): the tsv and relevel files were read only in part by the plan readers, and the ceo read was shallow; the build read the three tsv diffs in full.

## Risks

- The new row's own text must not contain the searched string in the files it greps; it lives in .loop/regression.tsv, which is not grepped.
- The row matches only the literal home-path form in the two named files; other spellings and new copies are not in this goal.
- A wiki page change cannot publish (C2743): no wiki.py or docs.py run here.
