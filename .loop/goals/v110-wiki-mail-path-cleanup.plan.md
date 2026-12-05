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

1. Red head: add row runbook-no-home-path to .loop/regression.tsv (land, category defect, link: the issue this goal opens, goal v110-wiki-mail-path-cleanup:3; command greps dev/toy/fixtures/Health.md and docs/wiki/How-to-use-Health.md for `~/.workflow-loop` with `grep -n`, prints `file:line` only, exits non-zero on any match; the build reads regression.py add --help first and uses `regression.py add`, never a hand edit). Add its line to .loop/regression-relevel.tsv. This head has the row and not the fix.
2. Seen red (C2296): on a relayed GO, push the red head and dispatch regression.yml with target runbook-no-home-path; then `regression.py red runbook-no-home-path --off-platform --runner linux-ci --commit <red sha>` (writes .loop/regression-red.tsv; tool only).
3. Fix: in the Output field of dev/toy/fixtures/Health.md:23 and docs/wiki/How-to-use-Health.md:134, replace `~/.workflow-loop/schedule/mail.env` with `<schedule home>/mail.env` (`LOOP_SCHEDULE_HOME`); change no other byte. The two files stay byte copies of each other (row health-round-runbook-guide unchanged). Verify with `git diff` that each file has exactly one changed line.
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

## PR notes

- Gap list: --not-in was dropped after the tool refused --in/--not-in without both; the goal froze without r2's Not-in, Searched and Adopts, which the plan carries (C2824).

## Risks

- The new row's own text must not contain the searched string in the files it greps; it lives in .loop/regression.tsv, which is not grepped.
- A wiki page change cannot publish (C2743): no wiki.py or docs.py run here.
