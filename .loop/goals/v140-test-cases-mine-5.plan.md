# Plan: test cases come only from the owner (v140-test-cases-mine-5)

Plan step, written before any review pass. It builds the design in `.loop/goals/v140-test-cases-mine-5.design.md` (commit 4bf297f88) and adds no file outside the Touches (the 51 frozen, plus `.github/workflows/regression.yml` and `skills/workflow-docs/scripts/spec_data.tsv`, added by the console, C4731). No local test runs: every test below runs on GitHub Actions, by script, as a pytest test. The only local run is the commit hook. Nothing here is a judgment call by an agent.

Files: docs/wiki/spec-FEAT.md, docs/wiki/spec-TEST.md, .github/CODEOWNERS, .loop/retired.tsv, skills/workflow-docs/scripts/cases.py, dev/toy/test-owner-cases.sh, .loop/regression.tsv, skills/workflow-regression/scripts/regression_rows.py, .github/workflows/regression-pr.yml, .github/workflows/quick-checks.yml, skills/workflow-docs/scripts/docs.py, skills/workflow-docs/scripts/sections.py, skills/workflow-docs/scripts/criteria.py, docs/wiki/Tests.md, docs/wiki/spec-ACCS.md, docs/wiki/spec-ADAPT.md, docs/wiki/spec-ADOPT.md, docs/wiki/spec-ASK.md, docs/wiki/spec-BDGT.md, docs/wiki/spec-BOARD.md, docs/wiki/spec-CDX.md, docs/wiki/spec-CLOCK.md, docs/wiki/spec-CNFG.md, docs/wiki/spec-COST.md, docs/wiki/spec-DCID.md, docs/wiki/spec-DLVR.md, docs/wiki/spec-FIND.md, docs/wiki/spec-FIRST.md, docs/wiki/spec-GOAL.md, docs/wiki/spec-GUARD.md, docs/wiki/spec-HLTH.md, docs/wiki/spec-LIMIT.md, docs/wiki/spec-MACH.md, docs/wiki/spec-MEANS.md, docs/wiki/spec-OPER.md, docs/wiki/spec-PACK.md, docs/wiki/spec-PIC.md, docs/wiki/spec-PRIN.md, docs/wiki/spec-PRTS.md, docs/wiki/spec-QUEUE.md, docs/wiki/spec-QUICK.md, docs/wiki/spec-RED.md, docs/wiki/spec-REVW.md, docs/wiki/spec-RLS.md, docs/wiki/spec-SAFE.md, docs/wiki/spec-SCAN.md, docs/wiki/spec-SIZE.md, docs/wiki/spec-TASK.md, dev/toy/test_owner_cases.py, .loop/case-runs.tsv, .loop/case-checkers.tsv, .github/workflows/regression.yml, skills/workflow-docs/scripts/spec_data.tsv
Lines: 1,500 estimated (cases.py about 350, the toy with its pytest source about 300, the 34 emptied Tests tables about 600 removed, the rest under 250)
Gates: quick-checks (the one required check on main), regression-pr; no gate is added and no GitHub setting changes
Classes: safety (the scans and guard hooks stop at delivery; CODEOWNERS is a merge guard)

## Done lines

The nine done lines are frozen. Each is named by its number, with the build step that meets it and its test row (the test rows are in "Tests", below).

Parts 1 to 5 are the build order below. Each line names the part that meets it, its test row (T rows and the 13 case rows are in "Tests") and the owner case that carries it out.

1. FEAT-2 text on spec-FEAT.md, now reading "with when it runs from case-runs.tsv and who checks it from case-checkers.tsv" (goal file done line 1): part 3 writes that text, naming both enum files; part 1 writes `.loop/case-runs.tsv` and `.loop/case-checkers.tsv`. The build counts the words (FEAT-8's limit is `60`). Test T1; cases FEAT-2 1 to 4.
2. FEAT-4 text on spec-FEAT.md: part 3 (60 words, exactly at the limit; a word-count assertion guards it); T2; cases FEAT-4 1 to 5.
3. FEAT-6 text on spec-FEAT.md: part 3; T3; cases FEAT-6 1 and 2.
4. TEST-2 text on spec-TEST.md: part 3; T4; cases TEST-2 1 to 3.
5. The Features page shows the who-writes-what table (part 3, copied from the owner-approved draft, the console draft sha 7342ee1a in the shared notes folder, under Where it runs, with its own bold lead-in line) and, right after it in the same commit, a table of the allowed values for each case's run moment and checker, generated from `.loop/case-runs.tsv` and `.loop/case-checkers.tsv` by cases.py, not hand-written; only the owner changes those two files; T5; case FEAT-2 4.
6. `.github/CODEOWNERS` and the owner's App steps: part 3 for the file, part 5 for the steps; the file's lines also cover `/.loop/case-runs.tsv` and `/.loop/case-checkers.tsv`, so a new value needs the owner's approval; T6; cases FEAT-4 1, 2, 4 and 5.
7. The docs check marks a requirement with no owner case as not checked, and a test naming no owner case is neither run nor counted at delivery; an owner-checked case is listed for the owner and counts once the owner marks it checked; and a case whose run moment is not in `.loop/case-runs.tsv` or whose checker is not in `.loop/case-checkers.tsv` fails the docs check: cases.py in parts 1 and 2, the calls in docs.py `cmd_check`, sections.py, criteria.py and regression_rows.py last in part 3; T7; cases FEAT-2 1, 3 and 4, FEAT-6 2, TEST-2 1 and 2.
8. One-time set-aside, and the scans and guard hooks stop at delivery, each kept: `cases.py retire --pages` in part 3, `retire --rows` and the quick-checks.yml gate last in part 4, the owner steps in part 5; T8 (machinery: no owner case covers it, P2).
9. Each of the four requirements has an owner case on its page and a test that carries it out, seen failing first on GitHub: the 13 case rows (FEAT-4 case 5 is the owner's); the pull request stays a draft until the owner has approved the pages; T9.

## Run-moment and checker enums (items 93, 94, 95; C4702, C4716)

- The case format is four lines: Given, When, Then, Checked by. The When line holds the run moment; there is no separate Runs line. Values are written exactly as in the two files.
- Part 1 writes `.loop/case-runs.tsv` (columns `value`, `meaning`; rows `before merge` and `daily on main`) and `.loop/case-checkers.tsv` (columns `value`, `meaning`; rows `script` and `owner`). Nothing else. In part 3 the Features page names both files (FEAT-2) and shows the table of allowed values generated from them, beside the who-writes-what table, in the same commit.
- Part 3's CODEOWNERS lines add `/.loop/case-runs.tsv` and `/.loop/case-checkers.tsv`.
- cases.py `check` fails any case whose run moment is not in the first file or whose checker is not in the second, and docs.py turns that into a FINDING. There is no other fit rule. T7 proves it for both fields.

## Corrections to the design (found by reading regression_rows.py and criteria.py)

- D2 named `active()` in regression_rows.py as where rows are chosen. It is not: `active(root, slug)` says whether a goal is still being built. The plan uses `cells_of(root, name)` (the one reader of .loop/regression.tsv in that file, line 35), which `read_rows`, `gaps` and `cmd_ids` all use. regression.py imports `cells_of` and `read_rows` from it (line 56). The change is two lines: when `name` is `regression.tsv` and `LOOP_CASES_ONLY` is set, keep only each row whose description names an existing owner case whose When is `before merge` (the owner's meaning of that value: the test run on a goal's pull request; a `daily on main` case runs in the scheduled run, which A7 leaves unchanged). regression_rows.py is about 115 lines, estimated 6.5 KB, so it is nowhere near 20,480; the build measures it with wc -c before editing.
- Stop condition for that change. Read in this step: regression.py `cmd_run` reads its rows through `read_rows` (regression.py line 210), and `cmd_criteria` (regression_rows.py line 77) and `cmd_ids` (line 103) do too, so the two-line change in `cells_of` reaches all three. With no row left, `cmd_run --reuse` prints `NO ROWS` and returns 0 (regression.py lines 212-214). Not read: tiers.py, completion.py, lanes.py, runs.py, levels_*.py and cutgate.py (which the tree shard runs after `run`). T7's pytest runs `regression.py run` on a fixture under `LOOP_CASES_ONLY=1` and asserts an unnamed row did not run. If it stays red because one of those files reads rows another way, the build stops and files that file name as a PENDING for the console; it does not edit regression.py or them.
- D3 said "not checked" is shown on the page by a render.py/criteria.py call. render.py is outside Touches, so the plan makes it one condition in criteria.py `test_rows()` instead: a row that names no owner case is skipped like a draft row (`if row[1] == "draft" or not cases.names(row): continue`), so the generated Tests tables show no test for it. The word "not checked" itself is carried by the docs-check NOTE and `cases.py status`.
- Finding (b), spec.py and render.py read whole in this step. spec.py `check()` (lines 91-153) records each spec page's sha256 in `skills/workflow-docs/scripts/spec_data.tsv` and fails `SPEC_PAGE_HASH` (lines 116-118) when a page differs from its recorded hash. spec_data.tsv is not in the Touches, and every page this goal edits (spec-FEAT.md, spec-TEST.md and the 34 emptied Tests tables) changes its hash, so the docs check would fail on all 36: one PENDING asks the console to add spec_data.tsv. spec.py itself needs no edit: it checks only the ten `###` headings in order (lines 119-121) and the `- **ID**` requirement lines (line 18), and the new Tests rows and the second table sit inside existing sections. render.py is not reached: `render()` skips every page whose `## ` sections are not the feature layout (lines 99-100), and spec pages use `###` headings, so none of their rows or tables reaches it; `front()` (line 146) reads only the `- **ID**` lines. criteria.py `contract` reaches only `feature_pages`, and `docs.tsv` was not read, so whatever maps the spec pages today is unchanged by a new row or table form.

- Engineering corrections, from reading the files in this step:
  - docs.py: `cmd_check` (lines 284-314) puts every item in `found`, then moves the NOTE items to `notes` (lines 295-296) and prints the rest as findings that fail. The one call is therefore `found += cases.problems(root)`, which returns the off-enum, no-form, stale-table and missing-case findings and the one NOTE. It replaces A1's `cases.notes(root)`; the same size, about 50 bytes in docs.py (20,226 of 20,480).
  - quick-checks.yml: A3 says the `flag` job reads "a step output". `flag` is another job and cannot read a step, so `quick-checks` gets a job `outputs:` entry (`scan`), and `flag` reads `needs.quick-checks.outputs.scan` in its `if:`.
  - sections.py `confidence(row, tests, runs)` (line 135) has no root. `cases.names` finds it once with `git rev-parse --show-toplevel` and caches the parsed pages for the process.
  - criteria.py `render` without `--tables` calls `gh` for main's run (sections.py `latest_full`, line 119) and rewrites the README, Home and Principles figures, which are outside the Touches. The build runs `criteria.py render --tables --check` first and `render --tables` only; a page outside the Touches that it would change is a stop.
  - spec_data.tsv `page` rows hold `page`, the file name, the principle and the sha256 (spec.py line 98). After the last edit to each of the 36 pages, one `python3 -I` step writes each page's sha256 into its row; any later edit to a page changes its hash row in the same pull request.
  - The FEAT-4 tests read GitHub's rules for main with `GET /repos/OWNER/REPO/rules/branches/main`, which the workflow token can read (the ruleset settings call needs administration, which that token does not have). The `pull_request` rule's `require_code_owner_review` answers FEAT-4 case 1, `require_last_push_approval` (or `dismiss_stale_reviews_on_push`) case 2, and the CODEOWNERS text naming both enum files case 4. If the repo uses classic branch protection instead of a ruleset the endpoint shows no rule and the tests stay red, as C4697 flag (a) already expects.
  - pytest marks: tests carry `@pytest.mark.case("FEAT-2.c1")` and `@pytest.mark.proves("FEAT-2")`. The marks are not registered anywhere in the Touches, so the runner passes `-W ignore::pytest.PytestUnknownMarkWarning`. cases.py `check` reads the marks in test_owner_cases.py, not a `# case:` comment (D1 of the design said a comment; pytest marks are what TEST-2 asks for).

## Console answers (C4676)

- A1 YES: docs.py gets `import cases` and `found += cases.notes(root)` after line 291 in `cmd_check`; sections.py `confidence()` gets `and cases.names(t)` in the `ran` condition (line 138), with `import cases` inside the function. Size plan below.
- A2 YES: regression_rows.py `cells_of()` drops unnamed rows under `LOOP_CASES_ONLY=1` (see Corrections); regression-pr.yml sets `LOOP_CASES_ONLY: "1"` as an `env:` on the shard step. The plan read regression_rows.py first.
- A3 YES: quick-checks.yml: the private-name step runs only while `.loop/retired.tsv` has no `guard` line for `quick-checks-private-scan` (a `grep -q` in its `run:`), and the `flag` job's `if:` gets a matching check through a step output. Effective only on merge; delete the line and it runs again.
- A4 YES: `cases.py retire --write` moves each Tests table's rows on the 34 other spec pages, whole, into retired.tsv as `case` lines, leaves the table header, and changes no other text. docs/wiki/Tests.md is regenerated by `criteria.py render`, not edited by hand. All 34 pages are in the Touches.
- A5: criteria.py (19,972 B, 508 free): the one `test_rows()` condition above, about 35 bytes, plus `import cases` inside the function, about 14 bytes; paid by trimming the module docstring line about `--tables`. Final size stays under 20,480.
- A6 NO edit to health.py or config.json. The health checks that go red once the scans stop, and the issue text for T2, are below. Evidence that health is not a merge gate for this pull request: quick-checks.yml says it is the ONE required check on main, and spec-GUARD and spec-TEST say health runs on the schedule and blocks no pull request. So no PENDING.
- A7: the scheduled run on main keeps running every row, and the schedule stays exactly as it is. The set-aside is at delivery only, through `LOOP_CASES_ONLY` set in regression-pr.yml. (C4731 P1 later put regression.yml in the Touches: two jobs are added beside the schedule, which is not changed; see Console answers (C4731).)
- A8: `.github/CODEOWNERS` names the owner's account jcl2018 (confirmed C4678). The App exists (charlie-agent-loop, App ID 6130545, installation 190790618). The plan creates no app, key or identity, changes no GitHub setting, and writes the owner's steps in the pull request body. "Require review from code owners" is turned on only on the console's word, after the pull request's own app-authored path works.
- A9: the owner's cases are fixed ("cases done", console C4723): 14 cases, FEAT-2 1-4, FEAT-4 1-5, FEAT-6 1-2, TEST-2 1-3. The plan names, per requirement, which done lines their tests serve: FEAT-2 cases 1-4 serve lines 1, 5 and 7; FEAT-4 cases 1-5 serve lines 2 and 6; FEAT-6 cases 1-2 serve lines 3 and 7; TEST-2 cases 1-3 serve lines 4, 7 and 8. The exact case-to-line map and each case's Checked by value are the table under Tests, read from the source file in this step.
- Flag (a): the plan does not place a key. The owner places the private key (an Actions secret is acceptable as the owner's own step; the owner holds the key; no session reads, asks for or handles it). Nothing here assumes the key exists. Tests that need the App's own token stay red until it exists.
- Flag (b): the installed permissions win: actions, contents, issues, pull_requests and workflows write; organization_projects write; metadata read; nothing else. The App steps in the pull request body ask for nothing beyond that.

## Console answers (C4697, carried over)

- P1 YES for that one job only: `pull-requests: write` and `contents: write` with the workflow's own token, and the throwaway pull request closed in the same job. The owner kept FEAT-4's throwaway-PR cases (C4723), so the job stays. Where it runs was a question for the console (FEAT-4 cases 1, 2 and 4 say daily on main); C4731 P1 answered it: regression.yml.
- P2 YES: the "case machinery check" step in quick-checks.yml is a check of the checker, named so in its step name, and is never counted as an owner case's test.
- P3 NO workaround: the pytest source is `dev/toy/test_owner_cases.py`, a normal pytest file in the frozen Touches; `dev/toy/test-owner-cases.sh` stays a thin runner that calls pytest on it.
- Finding (b): spec.py and render.py were read in this step (see Corrections): spec.py is reached through the page hash, so one PENDING asks for spec_data.tsv; render.py is not reached.
- OWNER: safety class approved (92 yes, C4721): the workflow edits under .github/, the scans and guard hooks stopped at delivery (effective only on the owner-approved merge) and the code owners file. The owner accepted that no test case covers a private name once the scan stops (C4720).

## Console answers (C4731)

Read in this step: regression.yml (1,571 lines), spec_data.tsv (485 lines), docs.py, sections.py, criteria.py. The sections below that cite a PENDING 1, 2 or 4, or a `Checked on:` line inside a case, were written before these answers; this section governs.

- P1 YES: `.github/workflows/regression.yml` is in the Touches. Two jobs are appended after `matrix-smoke`, the last job (line 1548). Lines 1 to 1571 stay byte for byte: the `on:` block and its schedule `17 */4 * * *` (line 7), the `regression` and `summary` jobs and `matrix-smoke` (C4676 A7 holds for the schedule). `owner-cases-daily`: `if` the ref is main; `permissions: contents: read` only; one step with the workflow's own token as `GH_TOKEN`, running `bash dev/toy/test-owner-cases.sh` on the case tests whose When is `daily on main`, which `cases.py keep` names from the pages (FEAT-4 cases 1, 2 and 4); timeout 10 minutes. `owner-cases-throwaway-pr`: the same `if`; `permissions` of `pull-requests: write` and `contents: write` and nothing else; it opens the throwaway pull request, reads its merge state, then closes it and deletes its branch in a step with `if: always()`, in the same job; timeout 5 minutes. They cannot be rows of the existing `regression` job, because that job removes `GH_TOKEN` from every row's environment (ROW_ENV, line 600), so a row cannot call GitHub. oc-FEAT-4-c3 (before merge) reads the pull request's author and head branch from the event file the runner sets (`GITHUB_EVENT_PATH`, not among the variables line 600 removes), in the regression-pr shard, with no token. Risk recorded: line 1 says `Written by workflow-regression`, so a tool that rewrites this file (the generator, regression.py workflow with actions.py, not read in this step) could drop the two jobs. A machinery test asserts both jobs are present and the original text is unchanged; if a check on GitHub or the generator fails on them, the build stops and files the generator's file name as a PENDING for the console. The plan does not edit it.
- P2 YES, the joined form: one Tests row per case, its four lines joined by `<br>`, only the list dash dropped, otherwise byte for byte from the source file (sha256 `8e2e267a…`, checked first). NO `Checked on` line inside the case: the case text is never touched. The owner's check goes in its own column: the Tests tables of the four pages that hold cases have the header `| ID | Test | Checked on |`, every copied row has that cell empty, and only the owner fills it (a date, YYYY-MM-DD). A Tests table with no case keeps `| ID | Test |`; the column comes with the first case a page gets. cases.py `check` fails a row with the wrong number of cells, naming the fix; `cases.py owner` lists every `owner` case whose cell is empty; an `owner` case counts only once its cell holds a date on main. `cases.py guard` also lists any change to a `Checked on` cell, so FEAT-2 case 2's step flags a loop pull request that fills one.
- P3 YES for FEAT-4: "when a merge is tried" is read from GitHub state (`reviewDecision`, `mergeStateStatus`, the rules endpoint), never a real merge, and those tests stay red until the owner turns on code-owner review. For "shows on its page" (FEAT-2 case 1, FEAT-6 cases 1 and 2): accepted only if the docs check writes the status into the spec-*.md file and a test reads that file. No function inside the Touches can, from what was read in this step: (a) "not enforced" depends on the latest regression run on main, which sections.py reads only with `gh run list` and `gh run download` (lines 119-132); a docs check on a pull request has no such result, and a written line would be one run's result, stale at the next. (b) docs.py `cmd_check` (lines 284-314) only prints and returns an exit code and writes no file, and docs.py has 254 bytes free; a writer in cases.py would be a second writer to every spec page. (c) Each spec page is hash-locked: spec_data.tsv holds its sha256 (page rows, lines 16 to 50 and 478) and spec.py fails SPEC_PAGE_HASH on a change, so every written status is a commit to a code-owned spec page plus a hash-row change, which waits for the owner's approving review each time, and FEAT-2 case 2 forbids the loop from changing a Tests-table line. (d) The only extra column P2 allows is the owner's `Checked on`. So one PENDING stays, at the end of this plan, for the console.
- P4 YES: `skills/workflow-docs/scripts/spec_data.tsv` is in the Touches. Its `page` rows are `page`, the file, the principle, the sha256 (spec_data.tsv lines 16 to 50 and 478; spec-FEAT.md is line 19, principle 1, and spec-TEST.md is line 21, principle 2; 485 lines in all). After the last edit to each of the 36 pages (spec-FEAT.md, spec-TEST.md and the 34 emptied ones), one `python3 -I` step, `cases.py rehash`, writes each page's sha256 into the fourth column of its row and changes no other byte of the file; it refuses if any other line would change. It is the last commit of part 3. A later edit to a spec page, the owner's included, needs `cases.py rehash` in the same pull request, or the docs check fails SPEC_PAGE_HASH; this is in the pull request body's owner steps. The code owners file names spec_data.tsv.

## The case on the page, who checks it, the enum table (items 91 to 96)

This section replaces D1's bracket marks (`[FEAT-2.c1 script]`) in the design: the owner's four lines now carry the checker themselves, so no mark is added to a case.

- What a case looks like on a page: one row of the page's Tests table, `| FEAT-2 | <case> |`. The first cell stays the requirement ID. The second cell is the owner's case as the source file has it, its lines joined by `<br>`: the heading line (`**FEAT-2 case 1** (no case means not checked)`), then `Given: ...`, `When: ...`, `Then: ...`, `Checked by: ...`. The copy script changes nothing inside a line; it drops only the list dash in front of each of the four lines and joins them. cases.py names a case by its heading (`FEAT-2 case 3`), and a test mark uses the same case as `FEAT-2.c3` (requirement, `.c`, the number). Numbers are never reused. The row has a third cell, the `Checked on` column (C4731 P2), empty on every copied row and filled only by the owner.
- Who checks it: the `Checked by:` line, a value from `.loop/case-checkers.tsv` (`script` or `owner`). A `script` case is met by a passing pytest test on GitHub Actions: a regression row whose description starts `[FEAT-2.c1]`, passing on main, seen failing first. An `owner` case is listed for the owner by `cases.py owner`.
- When it runs: the `When:` line, a value from `.loop/case-runs.tsv`. `before merge` is the test run on a goal's pull request; `daily on main` is the scheduled run on main. A row's selection at delivery follows it (see Corrections).
- The owner's check of an `owner` case: the owner fills that row's `Checked on` cell with a date, such as 2026-12-10, in their own pull request. The cell is its own column, never part of the case text and not an enum value; only the owner fills it, and a change to a spec page needs the owner's approving review once code owners are on (FEAT-4). An `owner` case counts only once its cell holds a date on main; with an empty cell it is listed as waiting for the owner. FEAT-4 case 5 is the only owner case today.
- The table of allowed values: on the Features page, inside `### Where it runs`, after the who-writes-what table, under its own bold lead-in line `**Run moments and who checks**`, the owner's three columns Field, Value, Meaning, one row per value: Runs (from case-runs.tsv) then Checked by (from case-checkers.tsv). `cases.py table` prints it from the two files; the docs check fails if the page's table differs from it (a FINDING that names the table), so the page can never disagree with the files. The `Meaning` text is each file's `meaning` column. The who-writes-what table (lead-in `**Who writes what**`) is copied by the same script from the approved draft (console draft sha 7342ee1a); no `###` heading is added, since spec.py allows exactly ten.

## Tests

Every test is a pytest function in `dev/toy/test_owner_cases.py` (console C4697 P3; it is in the frozen Touches). `dev/toy/test-owner-cases.sh` stays a thin runner: it installs pytest if it is missing and runs `python3 -m pytest -q dev/toy/test_owner_cases.py`, so one script command runs it on a machine and in GitHub Actions (TEST-2). Each function carries pytest marks naming the ID it proves and the case it carries out: `@pytest.mark.proves("FEAT-2")` and `@pytest.mark.case("FEAT-2.c1")`. A row's command is `bash dev/toy/test-owner-cases.sh oc_FEAT_2_c1`, and the runner passes the name to `pytest -k`.

The owner's 14 cases are fixed ("cases done", C4723). Source: `<home>/Library/Application Support/Claude/side-session-notes/local_0384e1e3-604c-4fb0-b76d-e05404ace0f8/owner-test-cases.md`, sha256 `8e2e267a6648a27cd43da254a9589108d21512a4487ee968c8517b67fc326679` (console C4727, item 96: FEAT-2 case 4's Given now says "When"; no other case changed; the old sha e8018d2a is not used). Each case is four lines, Given, When (`before merge` or `daily on main`), Then, Checked by (`script` or `owner`). A script copies the cases onto the spec pages' Tests tables byte for byte, after checking that sha first; no session retypes or rewords a case. The requirement texts come from the goal file's done lines, not from that file, and not from its DRAFT notes. This step read the file once, whole, to map the cases and did not compute its sha (no command for it was named); the build's script checks it before any copy.

One test row per case, each a pytest function in `dev/toy/test_owner_cases.py`, each carrying its Checked by value exactly as the case gives it. Row ids are `oc-FEAT-2-c1` and so on.

| Case (the owner's title) | When | Checked by | Serves done lines | Test row |
|---|---|---|---|---|
| FEAT-2 case 1 (no case means not checked) | before merge | script | 1, 7 | oc-FEAT-2-c1 |
| FEAT-2 case 2 (the loop can't add or change a case) | before merge | script | 1 | oc-FEAT-2-c2 |
| FEAT-2 case 3 (the form) | before merge | script | 1, 7 | oc-FEAT-2-c3 |
| FEAT-2 case 4 (only allowed values) | before merge | script | 1, 5, 7 | oc-FEAT-2-c4 |
| FEAT-4 case 1 (my review is required) | daily on main | script | 2, 6 | oc-FEAT-4-c1 |
| FEAT-4 case 2 (a new commit needs a new review) | daily on main | script | 2, 6 | oc-FEAT-4-c2 |
| FEAT-4 case 3 (the loop is the app) | before merge | script | 2 | oc-FEAT-4-c3 |
| FEAT-4 case 4 (the enum files are mine) | daily on main | script | 2, 5, 6 | oc-FEAT-4-c4 |
| FEAT-4 case 5 (my approval lets it merge) | before merge | owner | 2, 6 | none: listed for the owner by `cases.py owner` |
| FEAT-6 case 1 (no test means not enforced) | before merge | script | 3 | oc-FEAT-6-c1 |
| FEAT-6 case 2 (an old test doesn't count) | before merge | script | 3, 7 | oc-FEAT-6-c2 |
| TEST-2 case 1 (an unmarked test isn't run) | before merge | script | 4, 7 | oc-TEST-2-c1 |
| TEST-2 case 2 (the mark must point at a real case) | before merge | script | 4, 7 | oc-TEST-2-c2 |
| TEST-2 case 3 (one command everywhere) | before merge | script | 4 | oc-TEST-2-c3 |

That is 13 script cases with one test each and one owner case (FEAT-4 case 5), with no test, listed for the owner. Done lines 6, 8 and 9 have no owner case of their own for the machinery they ask for (the code owners file, the set-aside, the stop of the scans): T6 and T8 below check them as machinery, named so, and by TEST-2 they are neither run nor counted at delivery (P2).

The machinery tests T1 to T9 (not owner cases; each a pytest function without the `case` mark, run only by the "case machinery check" step, never counted, P2):

| Row | Done line | Pytest function proves | Seen failing first on GitHub (pushed before) |
|---|---|---|---|
| T1 | 1 | spec-FEAT.md FEAT-2 equals the text of done line 1 (it names case-runs.tsv and case-checkers.tsv) | part 1, before part 3 writes the text |
| T2 | 2 | spec-FEAT.md FEAT-4 equals the text of done line 2, at most 60 words | part 1, before part 3 |
| T3 | 3 | spec-FEAT.md FEAT-6 equals the text of done line 3 | part 1, before part 3 |
| T4 | 4 | spec-TEST.md TEST-2 equals the text of done line 4 | part 1, before part 3 |
| T5 | 5 | the who-writes-what table is under Where it runs on spec-FEAT.md, and the table of allowed values beside it equals `cases.py table` | part 1, before part 3 |
| T6 | 6 | `.github/CODEOWNERS` names the owner (jcl2018) for every path of D4, both enum files and (once added) spec_data.tsv, and for itself; no workflow file mentions an app key | part 1, before part 3 |
| T7 | 7 | a fixture: `cases.py` marks a requirement with no case `not checked`, drops an unnamed row under `LOOP_CASES_ONLY=1`, fails a run moment not in .loop/case-runs.tsv and a checker not in .loop/case-checkers.tsv (one test for both fields), and a fixture `regression.py run` skips an unnamed row | part 1 (the enum test) and part 2 (the rest) |
| T8 | 8 | retired.tsv holds every old row and Tests row, readable; every Tests table is empty; the quick-checks scan step is skipped only with its `guard` line | part 3 (pages), part 4 (rows and guard) |
| T9 | 9 | each of FEAT-2, FEAT-4, FEAT-6 and TEST-2 has at least one case on its page and, for each `script` case, a row naming it | part 3 |

Each of the 13 case tests (`oc_FEAT_2_c1` and so on) is pushed before the thing it tests exists, so its first run on GitHub is red; the PR body names both runs. The rows that name them are appended by `python3 -I` after the cases are on the pages (part 3). The red-first evidence for a case test is the part 2 push, where the "case machinery check" runs the whole file once; in its final form that step runs only `-m "not case"`, so it is a check of the checker (P2), not a counted test.

How each is seen failing first on GitHub: the commit that adds the test is pushed before the commit that adds the thing it tests; the run on that push is red; the next push is green. Both runs are named in the pull request body. No test is judged by an agent.

## Rules the tests and the guards follow (from the red team)

- No test ever merges. FEAT-4's Thens say "when a merge is tried, GitHub refuses it". A merge call on a throwaway pull request that changes a spec page would merge it into main while code-owner review is off, and it is off until the console's word. The tests read what GitHub says about the pull request and the branch rules (`reviewDecision` and `mergeStateStatus` through GraphQL, and the rules endpoint), and no test calls a merge or enables auto-merge. The console accepted this for FEAT-4 (C4731 P3); those tests stay red until the owner turns on code-owner review.
- The throwaway pull request job (P1), in regression.yml, in one job only: `permissions` of `pull-requests: write` and `contents: write`; `if` the head repository is this repository; a branch named from the run id; the pull request is opened non-draft (GitHub reports a draft as DRAFT, not as blocked), read, then closed and its branch deleted in a step that runs `if: always()` in the same job; opened with the workflow's own token, so it triggers no further workflow run. No secret, no app key.
- oc-FEAT-4-c3 ("a pull request opened by the loop"): the Given holds only for a pull request from a `loop/` branch, the branches the loop makes. For any other pull request the test calls `pytest.skip` (exit 0), not exit 77: regression.py treats 77 as "cannot run here" and files a to-do for it (lines 300-305), which would repeat on every pull request. So it is red only on a loop pull request whose author is not the app. Until the app opens them it is red on this goal's own pull request, as C4697 flag (a) says, and that red is not a required check (quick-checks is the one required check).
- The quick-checks guard reads the base branch's retired.tsv on a pull request (`git show origin/BASE:.loop/retired.tsv`), and the checked-out file on a push to main and in the merge queue. A pull request that adds a `guard` line therefore cannot turn off its own scan step: it takes effect after the merge. The guard match is anchored: a line that starts `guard`, a tab, the guard's id, a tab.
- The "case machinery check" step runs only tests not marked `case` in its final form (`-m "not case"`), so a case test that is red by design (FEAT-4 cases 1 to 4 until the setting, case 3 until the app) can never turn the required quick-checks red. During part 2 it runs the whole file once, so the first push shows the case tests failing first on GitHub; the PR body names that run.
- The code owners file also names `/skills/workflow-docs/scripts/spec_data.tsv` (in the Touches, C4731 P4) and both enum files, so the hash of a spec page, a value in an enum and a guard line cannot change without the owner. It does not name the workflow files, because FEAT-4 and done line 6 list only the spec pages, the release briefs and the settings file; a pull request from the loop could therefore edit a workflow (for example drop `LOOP_CASES_ONLY`). That is listed for the owner in the pull request body, not decided here.
- Before any push: the leak readers (two passes) read every new and changed file, retired.tsv included, since it copies earlier rows' commands. This plan reads no private-name list.

Note (C4731): the review sections below are as written before the console's answers. Where they cite PENDING 1, 2 or 4, or a `Checked on:` line inside a case, "Console answers (C4731)" governs.

## Review: CEO (pass 1 of 3)

Read the plan as it stood after the console answers, the 14 cases and the C4724 order. Is it the right thing, in the right order, at the right size?

- Finding C1 (right order, kept): could the 34-page set-aside move to part 4 and shorten the usable part? No. FEAT-2 case 3 says a case with no given, when or then fails the docs check, and every old Tests row has none, so the old rows must leave the pages in the same part that turns the check on. Kept as written; the reason is now in part 3.
- Finding C2 (usable part not stated): the plan never said what the owner can do when the first draft pull request exists. Added "What the owner has at the first draft pull request" under the build order.
- Finding C3 (ETA): parts 1 to 3 are 550 active minutes of a 752-minute estimate (ETA 940 with margin), so the usable part is 73 percent of the build. Nothing to cut: part 4 and 5 are already after it. Recorded, no change.
- Finding C4 (three PENDINGs block the record): the plan can only be recorded once the console answers the PENDINGs; each has a recommendation, and none needs the owner's words. No change.
- Changed: the build order paragraph above.

## Review: design (pass 2 of 3)

Read the plan as it stood after pass 1. The design here is what the owner sees and edits: the case on the page, the two tables, the words.

- Finding D1 (the design file is stale on one point): D1 of the design still puts `[FEAT-2.c1 script]` marks in brackets. The owner's four lines now carry the checker, so the bracket would be a second, retyped copy that can disagree. Changed: the section "The case on the page" says the bracket marks are dropped, and how a case is named.
- Finding D2 (a case is four lines, a table row is one): the plan never said how four lines sit in a `| ID | Test |` row. Changed: one row, the lines joined by `<br>`, the list dash dropped, nothing inside a line changed. This is a form choice the owner should see, so it is PENDING 2.
- Finding D3 (where the owner's check goes): the old plan kept a date in the bracket. Changed: one line, `Checked on: DATE`, added by the owner to an `owner` case; never in the copied text, never an enum value.
- Finding D4 (the enum table can drift): "generated" with no check is a hand-written table. Changed: `cases.py table` prints it and the docs check fails if the page differs; test T5 asserts the same.
- Finding D5 (the owner's words about the page): FEAT-2 case 1 and FEAT-6 cases 1 and 2 say the requirement "shows" as not checked or not enforced "on its page"; the generator of that page view (render.py, viewer.py, tests.py) is outside the Touches and not changed. Without it the words appear in `cases.py status`, the docs check NOTE and the Confidence count. The case texts are not reworded; this is PENDING 3.
- Finding D6 (names): the owner calls a case "FEAT-2 case 3"; tests mark it `FEAT-2.c3`. Both forms are kept and mapped, and a finding uses the owner's form.
- Changed: the section "The case on the page, who checks it, the enum table"; PENDINGs 2 and 3 added at the end.

## Review: engineering (pass 3 of 3)

Read the plan as it stood after pass 2, against the files read in this step.

- Finding E1 (a split that cannot happen): the plan and design said to split `retire` into retire.py past 17,000 bytes. A new file is outside the 51 Touches. Changed: the size plan now says no second module; past 18,500 bytes the build stops with a PENDING.
- Finding E2 (a render that reaches outside the Touches): plain `criteria.py render` would call `gh` and rewrite README, Home and Principles. Changed: `render --tables` only, and `--check` first (Corrections).
- Finding E3 (docs.py call): `cases.notes` returns only a NOTE, but the new checks must fail. Changed to `cases.problems`, same size.
- Finding E4 (the guard gate cannot read a step output across jobs): changed to a job output.
- Finding E5 (confidence has no root): `cases.names` finds and caches it.
- Finding E6 (page hash): the hash rows must be rewritten after the last page edit, by a script. Changed (Corrections); needs the PENDING for spec_data.tsv.
- Finding E7 (the FEAT-4 tests cannot use the settings API): the token has no administration read. Changed to the rules-for-a-branch endpoint (Corrections).
- Finding E8 (marks): a pytest file takes marks, not a comment. Changed (Corrections, Tests).
- Finding E9 (selection by When): `cells_of` keeps a row only if a case it names is `before merge`; the scheduled run is unchanged, so the daily cases still run every day.
- Finding E10 (daily on main has no home): FEAT-4 cases 1, 2 and 4 say daily on main, and the P1 job (the throwaway pull request) is in regression-pr.yml, which runs on pull requests. The scheduled workflow, regression.yml, is not in the Touches and was not read in this step. PENDING 1 asks the console to add it.
- Finding E11 (FEAT-2 case 2 has no mechanism): "a pull request from the loop that changes a line in a Tests table" needs a quick-checks step. Added to part 2: `cases.py guard BASE HEAD` lists the case lines a diff adds, changes or deletes; the step runs it on pull requests and fails, naming the case, when the author is the loop's app login. Today every loop pull request is opened as the owner's account, so it cannot fire on this goal's own pull request; the fixture test gives the author as an argument.
- Finding E12 (retire runs twice): `retire` is one-time per part: `--pages` in part 3 and `--rows` in part 4, each refusing a second run.
- Changed: size plan, Corrections, Tests, build order.

## Review: red team (pass 1 of 2)

Read the plan as it stood after pass 3, trying to break it: what can the loop, a pull request author or a bad run do that the owner did not allow?

- Finding R1 (critical, fixed): the FEAT-4 tests as the owner worded them ("when a merge is tried") could merge a throwaway spec-page change into main. Changed: no test calls a merge; they read GitHub's state ("Rules the tests and the guards follow").
- Finding R2 (fixed): the quick-checks guard would read a `guard` line from the pull request's own branch, so a pull request could stop its own scan before the merge, against "every scan stays on until the merge". Changed: read the base branch on a pull request.
- Finding R3 (fixed): the machinery step in its first design could turn the required check red for ever once case tests are red by design. Changed: `-m "not case"` in its final form.
- Finding R4 (fixed): oc-FEAT-4-c3 as a plain "author is the app" test would be red on every pull request, including the owner's own. Changed: the Given is a `loop/` branch; other pull requests skip.
- Finding R5 (fixed): the hash row, the enum files and retired.tsv are the locks on this design; each is a file a pull request could change. They are added to the code owners file (spec_data.tsv after the PENDING).
- Finding R6 (recorded for the owner): the workflow files are not code-owned (done line 6 and FEAT-4 list three things), so a loop pull request could edit `LOOP_CASES_ONLY` or the guard step. In the pull request body as an owner choice; not decided here.
- Finding R7 (recorded): a pull request that changes a case's When from `before merge` to `daily on main` drops its test from the delivery run; the change is a spec-page edit, covered by the owner's review once on. Before that, it is covered by the rule and the FEAT-2 case 2 step only for loop-authored pull requests.
- Finding R8 (recorded): retired.tsv copies old rows' commands; the leak readers read it before any push.
- Changed: the section "Rules the tests and the guards follow".

## Time limits (minutes)

- the case machinery check in quick-checks: 5
- the whole quick-checks job: 10 (unchanged)
- the throwaway pull request job: 5, in regression.yml; the daily FEAT-4 job: 10, in regression.yml
- the regression-pr shard job: 45 (unchanged)
- one GitHub cycle (push, run, read result): at most 12
- the build: 752 active minutes from build to pull request (the Estimate line below)

## Size plan

| File | Today | Plan | After |
|---|---|---|---|
| docs.py | 20,226 | `import cases` (13 B) and `found += cases.problems(root)` (33 B), about 50 B; if the check does not pass, drop the comment on line 189 or 191 | about 20,276, under 20,480 |
| criteria.py | 19,972 | one condition and a lazy import, about 50 B, paid by trimming the `--tables` docstring lines (about 110 B) | about 19,910 |
| sections.py | 18,238 | one condition and a lazy import, about 40 B | about 18,280 |
| regression_rows.py | about 6.5 KB (measured at build) | two lines in `cells_of`, about 120 B | under 7 KB |
| cases.py | new | target 14,000. It parses cases and the two files, the enum table, `check`, `status`, `notes`, `problems`, `keep`, `names`, `owner`, `guard`, `rehash`, `retire` and `retired`. No second module: a new file would be outside the Touches, so if it passes 18,500 at build the build stops and files a PENDING for a module name | under 20,480 |
| test_owner_cases.py | new | the pytest source, one function per row (console C4697 P3) | under 20,480 |
| test-owner-cases.sh | new | thin runner, no cap like the Python scripts | under 2 KB |
| regression.yml | 1,571 lines | two jobs appended after `matrix-smoke`, about 60 lines; no cap on a workflow file; the first 1,571 lines unchanged | about 1,630 lines |
| spec_data.tsv | 485 lines | the sha256 column of 36 `page` rows rewritten by `cases.py rehash`; no line added or removed | 485 lines |

`dev/package.py --static` (the size limits step of quick-checks) is the measurement on GitHub; the build also reads sizes with wc -c.

## Health checks that go red once the scans stop (A6)

From the docs read (How-to-use-Guardrails, spec-GUARD, spec-SCAN): the Security and privacy group's `private` and `scan-hook` checks (the DEL-9 guardrail), the Controls group (HLT-2: a guardrail that is off or broken), and GUARD-4's reading of secret scanning, push protection and the code owners file. They fail or warn once the private-name scan hook or the other scans stop. They are health.py's (T2), so this goal does not edit them. Issue text for T2, filed by a later step, not now:

> Title: health should read the retired list for guards that were turned off on purpose.
> v140-test-cases-mine-5 adds `.loop/retired.tsv`. A line of kind `guard` there means the owner switched that scan or hook off at delivery, kept so one deletion turns it back on. Please make the `private` and `scan-hook` checks (Security and privacy), the Controls group (HLT-2) and GUARD-4's reads treat a retired guard as set aside, not as broken, and show it as `retired`. The file format is `kind<TAB>id<TAB>source<TAB>date<TAB>text`. Nothing else changes.

## Build order for one night, in commits

Order from the console (C4724; the owner starts moving every feature onto owner test cases tomorrow morning): the usable part lands first and is pushed as a draft pull request as soon as it passes. Parts 1 to 3 together are 550 active minutes. Pushes are build-step checkpoints (a later brief), never before the plan is approved, and every scan and hook stays on throughout, this goal's own pushes included.

1. The case format and the two enum files (120 min). cases.py reads a case (Given, When, Then, Checked by) and the two files; `.loop/case-runs.tsv` and `.loop/case-checkers.tsv` with their starting values; dev/toy/test_owner_cases.py with the first pytest functions (oc-FEAT-2-c3 and oc-FEAT-2-c4 first, T7), pushed red before cases.py exists.
2. The docs check (200 min). cases.py `check`, `status`, `notes`, `keep`, `names`, `owner`; the pytest functions for oc-FEAT-2-c1, c2, oc-FEAT-6-c1, c2, oc-TEST-2-c1 to c3 and T1, T3, T4, T7, each pushed red first; the quick-checks "case machinery check" and the FEAT-2 case 2 step. The calls into docs.py, sections.py, criteria.py and regression_rows.py are the last commit of part 3, not of part 2, so the docs check stays green until the pages hold cases.
3. The four requirement texts, both tables on the Features page, the code owners file and the owner's cases on the pages (230 min). The 14 cases are copied by script onto the four spec pages' Tests tables (sha checked first); the Tests tables of the other 34 pages are emptied and every old Tests row goes to retired.tsv as a `case` line in the same commit as the first case (a page may not hold an old row and a case, since an old row has no given, when or then); spec-FEAT.md and spec-TEST.md get the four texts and the Features page gets the who-writes-what table and the generated table of allowed values; `.github/CODEOWNERS`; the hash rows in spec_data.tsv, rewritten last by `cases.py rehash` (C4731 P4); then the calls into docs.py, sections.py, criteria.py and regression_rows.py; the row for each script case by `python3 -I` append. Then the draft pull request.
4. The rest (160 min): the `row` lines in retired.tsv for every earlier regression row (set aside by selection, regression.tsv is never rewritten); `LOOP_CASES_ONLY` in regression-pr.yml and the daily FEAT-4 job and the throwaway pull request job, both in regression.yml beside the schedule (C4731 P1); the scans and guard hooks stop last: the quick-checks.yml gate on `guard` lines in retired.tsv and the `guard` lines themselves, effective only on the owner-approved merge; the red-first cycles that remain.
5. Owner steps in the pull request body (the App, the review setting, the machine-local scan hook, the Claude Code hooks, GitHub secret scanning and push protection), and the pull request kept a draft until the owner has approved the pages (42 min).

Expected active minutes: part 1 is 120, part 2 is 200, part 3 is 230, parts 1 to 3 together 550, part 4 is 160 and part 5 is 42: 752 in all.

What the owner has at the first draft pull request (end of part 3): the four texts and both Features-page tables as approved; the 14 cases on the four pages, each in the four-line form; every other Tests table empty and its old rows in retired.tsv; a docs check that fails a case with no given, when or then, or with a run moment or checker not in the two files, and notes every requirement with no owner case as not checked; and the code owners file. That is what the owner needs to start putting each feature's cases on its page tomorrow morning. The scans and guard hooks are still on, and nothing in part 4 or 5 is needed to start.

Left for the owner: put each feature's own cases on its page after the draft pull request; check FEAT-4 case 5 and fill its `Checked on` cell; after any edit to a spec page, run `cases.py rehash` in the same pull request so its hash row follows; create and install the App's key, the repository variable and the secret if they use one; turn on "require review from code owners" only on the console's word; the machine-local scan hook, the Claude Code hooks and GitHub's own secret scanning and push protection; decide whether the workflow files should be code-owned (Review: red team, R6); know that FEAT-4 cases 1 to 4 and oc-FEAT-4-c3 are red by design until the setting and the app exist; approve the pull request.

Estimate: 752 active minutes from build to pull request

## Review: red team rerun (pass 2 of 2)

Read the plan as it stood after the first red team pass, and again from the top for contradictions.

- Finding RR1 (stale text, fixed): the done lines, the enum bullets and the Tests table still named "commit 1 to 9" and "red until cases done", from the carried-over plan. Changed: every done line, the enum bullets, A9 and the Tests table now name parts 1 to 5; the T rows are the machinery tests and the 13 case rows are listed beside them.
- Finding RR2 (exit 77, fixed): the first red team fix made oc-FEAT-4-c3 exit 77 for non-loop pull requests, but regression.py files a to-do for a 77 on every run (lines 300-305). Changed to `pytest.skip`, exit 0.
- Finding RR3 (numbering, fixed): the reviews cite PENDING 1 to 3 and the console answers add a fourth for spec_data.tsv. The PENDINGs below are numbered in the order the text cites them: 1 regression.yml, 2 the form of a case, 3 the wording of two Thens, 4 spec_data.tsv. The console answered 1, 2 and 4 (C4731); PENDING 3 is cut to its second half, at the end of this plan.
- Finding RR4 (old PENDINGs answered, fixed): the three PENDINGs of the carried-over plan are answered by P1, P2 and P3 and by the cases, and are removed.
- Finding RR5 (health issue, fixed): the issue text for T2 named the goal v140-test-cases-mine-2; now mine-5.
- Residual (recorded): the plan does not read tiers.py, completion.py, lanes.py, runs.py, levels_*.py, cutgate.py, docs.tsv, regression.yml, tests.py, viewer.py or the whole of the owner's spec pages other than FEAT and TEST; each is covered by a stop condition above (T7's fixture, `render --tables --check`, the GitHub runs), not assumed.
- Residual (recorded): the sha of the owner's cases file was not computed in this step; the copy script checks it first.
- No finding that makes the plan wrong remains. Reads stopped at two red team passes, as the rule says.

PENDING: console: "shows on its page" (FEAT-2 case 1; FEAT-6 cases 1 and 2) cannot be written into the spec-*.md file inside the Touches, so no test can read it there. From the files read: "not enforced" needs the latest regression run on main, which only `gh run list` and `gh run download` give (sections.py lines 119-132), so a written line would be one run's result and stale at the next; docs.py `cmd_check` (lines 284-314) writes no file and has 254 bytes free; and every spec page is hash-locked in spec_data.tsv (spec.py SPEC_PAGE_HASH, lines 116-118) and code-owned, so each written status would be a commit to a spec page that waits for the owner's approval, while FEAT-2 case 2 forbids the loop from changing a Tests-table line. Until you decide, the words are carried by `cases.py status`, the docs-check NOTE and the Confidence count, and no case text is reworded. Options: accept that carrying; or put the status writer (and its owner-review path) in a goal of its own. Recommended: accept the carrying for this goal, with the writer as a follow-up goal.
