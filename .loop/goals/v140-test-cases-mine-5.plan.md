# Plan: test cases come only from the owner (v140-test-cases-mine-5)

Plan step, written before any review pass. It builds the design in `.loop/goals/v140-test-cases-mine-5.design.md` (commit 4bf297f88) and adds no file outside the 51 frozen Touches. No local test runs: every test below runs on GitHub Actions, by script, as a pytest test. The only local run is the commit hook. Nothing here is a judgment call by an agent.

Files: docs/wiki/spec-FEAT.md, docs/wiki/spec-TEST.md, .github/CODEOWNERS, .loop/retired.tsv, skills/workflow-docs/scripts/cases.py, dev/toy/test-owner-cases.sh, .loop/regression.tsv, skills/workflow-regression/scripts/regression_rows.py, .github/workflows/regression-pr.yml, .github/workflows/quick-checks.yml, skills/workflow-docs/scripts/docs.py, skills/workflow-docs/scripts/sections.py, skills/workflow-docs/scripts/criteria.py, docs/wiki/Tests.md, docs/wiki/spec-ACCS.md, docs/wiki/spec-ADAPT.md, docs/wiki/spec-ADOPT.md, docs/wiki/spec-ASK.md, docs/wiki/spec-BDGT.md, docs/wiki/spec-BOARD.md, docs/wiki/spec-CDX.md, docs/wiki/spec-CLOCK.md, docs/wiki/spec-CNFG.md, docs/wiki/spec-COST.md, docs/wiki/spec-DCID.md, docs/wiki/spec-DLVR.md, docs/wiki/spec-FIND.md, docs/wiki/spec-FIRST.md, docs/wiki/spec-GOAL.md, docs/wiki/spec-GUARD.md, docs/wiki/spec-HLTH.md, docs/wiki/spec-LIMIT.md, docs/wiki/spec-MACH.md, docs/wiki/spec-MEANS.md, docs/wiki/spec-OPER.md, docs/wiki/spec-PACK.md, docs/wiki/spec-PIC.md, docs/wiki/spec-PRIN.md, docs/wiki/spec-PRTS.md, docs/wiki/spec-QUEUE.md, docs/wiki/spec-QUICK.md, docs/wiki/spec-RED.md, docs/wiki/spec-REVW.md, docs/wiki/spec-RLS.md, docs/wiki/spec-SAFE.md, docs/wiki/spec-SCAN.md, docs/wiki/spec-SIZE.md, docs/wiki/spec-TASK.md, dev/toy/test_owner_cases.py, .loop/case-runs.tsv, .loop/case-checkers.tsv
Lines: 1,500 estimated (cases.py about 350, the toy with its pytest source about 300, the 34 emptied Tests tables about 600 removed, the rest under 250)
Gates: quick-checks (the one required check on main), regression-pr; no gate is added and no GitHub setting changes
Classes: safety (the scans and guard hooks stop at delivery; CODEOWNERS is a merge guard)

## Done lines

The nine done lines are frozen. Each is named by its number, with the build step that meets it and its test row (the test rows are in "Tests", below).

1. FEAT-2 text on spec-FEAT.md, now reading "with when it runs from case-runs.tsv and who checks it from case-checkers.tsv" (goal file done line 1): commit 2 writes that text, naming both enum files, and writes `.loop/case-runs.tsv` and `.loop/case-checkers.tsv` in the same commit; the build counts its words and keeps it as short as the old text allowed; test row T1.
2. FEAT-4 text on spec-FEAT.md: commit 2 (60 words, exactly at the limit; a word-count assertion guards it); T2.
3. FEAT-6 text on spec-FEAT.md: commit 2; T3.
4. TEST-2 text on spec-TEST.md: commit 2; T4.
5. The Features page shows the who-writes-what table (commit 2, copied from the owner-approved draft, the console draft sha 7342ee1a in the shared notes folder, under Where it runs, with its own bold lead-in line) and, right after it in the same commit, a table of the allowed values for each case's run moment and checker, generated from `.loop/case-runs.tsv` and `.loop/case-checkers.tsv` by cases.py, not hand-written; only the owner changes those two files; T5.
6. `.github/CODEOWNERS` and the owner's App steps: commit 3; the file's lines also cover `/.loop/case-runs.tsv` and `/.loop/case-checkers.tsv`, so a new value needs the owner's approval; T6.
7. The docs check marks a requirement with no owner case as not checked, and a test naming no owner case is neither run nor counted at delivery; an owner-checked case is listed for the owner and counts once the owner marks it checked; and a case whose run moment is not in `.loop/case-runs.tsv` or whose checker is not in `.loop/case-checkers.tsv` fails the docs check (cases.py, commit 1, reads both files; the call in docs.py `cmd_check` turns the failure into a FINDING; the other calls are in sections.py, criteria.py and regression_rows.py, commit 5); T7.
8. One-time set-aside, and the scans and guard hooks stop at delivery, each kept: `cases.py retire` (commit 4), the quick-checks.yml gate (commit 6) and the owner steps (commit 8); T8.
9. Each of the four requirements has an owner case and a test that carries it out, seen failing first on GitHub, draft pull request: waits for the owner's "cases done" (commit 9); T9.

## Run-moment and checker enums (items 93, 94, 95; C4702, C4716)

- The case format is four lines: Given, When, Then, Checked by. The When line holds the run moment; there is no separate Runs line. Values are written exactly as in the two files.
- Commit 2 writes `.loop/case-runs.tsv` (columns `value`, `meaning`; rows `before merge` and `daily on main`) and `.loop/case-checkers.tsv` (columns `value`, `meaning`; rows `script` and `owner`). Nothing else. The Features page names both files (FEAT-2) and shows the table of allowed values generated from them, beside the who-writes-what table, in the same commit.
- Commit 3's CODEOWNERS lines add `/.loop/case-runs.tsv` and `/.loop/case-checkers.tsv`.
- cases.py `check` fails any case whose run moment is not in the first file or whose checker is not in the second, and docs.py turns that into a FINDING. There is no other fit rule. T7 proves it for both fields.

## Corrections to the design (found by reading regression_rows.py and criteria.py)

- D2 named `active()` in regression_rows.py as where rows are chosen. It is not: `active(root, slug)` says whether a goal is still being built. The plan uses `cells_of(root, name)` (the one reader of .loop/regression.tsv in that file, line 35), which `read_rows`, `gaps` and `cmd_ids` all use. regression.py imports `cells_of` and `read_rows` from it (line 56). The change is two lines: when `name` is `regression.tsv` and `LOOP_CASES_ONLY` is set, drop each row whose description names no existing owner case. regression_rows.py is about 115 lines, estimated 6.5 KB, so it is nowhere near 20,480; the build measures it with wc -c before editing.
- Stop condition for that change: regression.py's `run` (not read, not in Touches) is assumed to read rows through `read_rows`. T7's pytest runs `regression.py run` on a fixture under `LOOP_CASES_ONLY=1` and asserts an unnamed row did not run. If that test stays red because `run` reads rows another way, the build stops and files the file name as a PENDING for the console; it does not edit regression.py.
- D3 said "not checked" is shown on the page by a render.py/criteria.py call. render.py is outside Touches, so the plan makes it one condition in criteria.py `test_rows()` instead: a row that names no owner case is skipped like a draft row (`if row[1] == "draft" or not cases.names(row): continue`), so the generated Tests tables show no test for it. The word "not checked" itself is carried by the docs-check NOTE and `cases.py status`.
- spec.py and render.py are read by the docs check for spec pages and are not in Touches. The new Tests row form `[FEAT-2.c1 owner] Given ...` and the second table under Where it runs may trip a check in spec.py. The first quick-checks run on GitHub (commit 2) answers it; if spec.py refuses the form, the build changes the form inside the spec pages (for example a trailing marker instead of a bracket) and does not edit spec.py.

## Console answers (C4676)

- A1 YES: docs.py gets `import cases` and `found += cases.notes(root)` after line 291 in `cmd_check`; sections.py `confidence()` gets `and cases.names(t)` in the `ran` condition (line 138), with `import cases` inside the function. Size plan below.
- A2 YES: regression_rows.py `cells_of()` drops unnamed rows under `LOOP_CASES_ONLY=1` (see Corrections); regression-pr.yml sets `LOOP_CASES_ONLY: "1"` as an `env:` on the shard step. The plan read regression_rows.py first.
- A3 YES: quick-checks.yml: the private-name step runs only while `.loop/retired.tsv` has no `guard` line for `quick-checks-private-scan` (a `grep -q` in its `run:`), and the `flag` job's `if:` gets a matching check through a step output. Effective only on merge; delete the line and it runs again.
- A4 YES: `cases.py retire --write` moves each Tests table's rows on the 34 other spec pages, whole, into retired.tsv as `case` lines, leaves the table header, and changes no other text. docs/wiki/Tests.md is regenerated by `criteria.py render`, not edited by hand. All 34 pages are in the Touches.
- A5: criteria.py (19,972 B, 508 free): the one `test_rows()` condition above, about 35 bytes, plus `import cases` inside the function, about 14 bytes; paid by trimming the module docstring line about `--tables`. Final size stays under 20,480.
- A6 NO edit to health.py or config.json. The health checks that go red once the scans stop, and the issue text for T2, are below. Evidence that health is not a merge gate for this pull request: quick-checks.yml says it is the ONE required check on main, and spec-GUARD and spec-TEST say health runs on the schedule and blocks no pull request. So no PENDING.
- A7: regression.yml is not touched. The scheduled run on main keeps running every row. The set-aside is at delivery only, through `LOOP_CASES_ONLY` set in regression-pr.yml.
- A8: `.github/CODEOWNERS` names the owner's account jcl2018 (confirmed C4678). The App exists (charlie-agent-loop, App ID 6130545, installation 190790618). The plan creates no app, key or identity, changes no GitHub setting, and writes the owner's steps in the pull request body. "Require review from code owners" is turned on only on the console's word, after the pull request's own app-authored path works.
- A9: the owner's cases are fixed ("cases done", console C4723): 14 cases, FEAT-2 1-4, FEAT-4 1-5, FEAT-6 1-2, TEST-2 1-3. The plan names, per requirement, which done lines their tests serve: FEAT-2 cases 1-4 serve lines 1, 5 and 7; FEAT-4 cases 1-5 serve lines 2 and 6; FEAT-6 cases 1-2 serve lines 3 and 7; TEST-2 cases 1-3 serve lines 4, 7 and 8. Which case goes to which single line is not decided here: this step does not open the source file (see Tests, PENDING).
- Flag (a): the plan does not place a key. The owner places the private key (an Actions secret is acceptable as the owner's own step; the owner holds the key; no session reads, asks for or handles it). Nothing here assumes the key exists. Tests that need the App's own token stay red until it exists.
- Flag (b): the installed permissions win: actions, contents, issues, pull_requests and workflows write; organization_projects write; metadata read; nothing else. The App steps in the pull request body ask for nothing beyond that.

## Checked by (item 91)

- Where the mark and its date live: on the spec page, in the case's own Tests row, in the brackets after the case ID (D1): `[FEAT-2.c1 script]` or `[FEAT-2.c1 owner 2026-12-10]`. Nowhere else. A change to that row is a change to a spec page, so it waits for the owner's approving review (FEAT-4) once code owners are on.
- A `script` case is met by a passing pytest test on GitHub Actions: a regression row whose description names it, passing on main, seen failing first. An `owner` case is listed for the owner by `cases.py owner` and counts only once the owner has put a date in its brackets and approved that change (done lines 1, 3 and 7).
- Each case's test row carries its checked-by value from the owner's mark. The plan's default proposal, which the owner overrides at "cases done": `script` wherever a pytest can decide on GitHub from files or the GitHub API; `owner` where it needs the owner's own eyes or the App.

## Tests

Every test is a pytest function in `dev/toy/test_owner_cases.py` (console C4697 P3; it is in the frozen Touches). `dev/toy/test-owner-cases.sh` stays a thin runner: it installs pytest if it is missing and runs `python3 -m pytest -q dev/toy/test_owner_cases.py`, so one script command runs it on a machine and in GitHub Actions (TEST-2). Each function is marked with the ID it proves and the case it carries out (`# case: FEAT-2.c1`).

The owner's 14 cases are fixed. Source: `<home>/Library/Application Support/Claude/side-session-notes/local_0384e1e3-604c-4fb0-b76d-e05404ace0f8/owner-test-cases.md`, sha256 `e8018d2af1db00fc6b2ca3089d3ce079f2741b9ba199ab8cd744e34f128e29a1`. Each case is four lines, Given, When (`before merge` or `daily on main`), Then, Checked by (`script` or `owner`). A script copies the cases onto the spec pages' Tests tables byte for byte, after checking that sha first; no session retypes or rewords a case. The requirement texts come from the goal file's done lines, not from that file. Each case gets one test row below, carrying its Checked by value as the case gives it. FEAT-4 case 5 is Checked by owner and is listed for the owner. The owner kept FEAT-4's throwaway-PR cases, so the throwaway pull request job stays (PENDING 1).

| Case | Serves done lines | Test row | Checked by |
|---|---|---|---|
| FEAT-2 c1 to c4 | 1, 5, 7 | one row each, T-F2-1 to T-F2-4 | as each case says |
| FEAT-4 c1 to c4 | 2, 6 | one row each, T-F4-1 to T-F4-4 | as each case says |
| FEAT-4 c5 | 2, 6 | T-F4-5, listed for the owner by `cases.py owner` | owner |
| FEAT-6 c1 to c2 | 3, 7 | T-F6-1, T-F6-2 | as each case says |
| TEST-2 c1 to c3 | 4, 7, 8 | T-T2-1 to T-T2-3 | as each case says |

| Row | Done line | Pytest function proves | Default checked-by | Seen failing first on GitHub | Red until |
|---|---|---|---|---|---|
| T1 | 1 | spec-FEAT.md FEAT-2 equals the new text of done line 1, which names case-runs.tsv and case-checkers.tsv; a requirement with no case gives the not-checked NOTE | script | commit 1 pushes the test before the text exists: quick-checks fails; commit 2 turns it green | "cases done" for the case-carrying rows |
| T2 | 2 | FEAT-4 text equals the approved text (60 words); the ruleset is read through the GitHub API; one throwaway pull request is opened, its merge is refused, and it is closed | script for the text and ruleset read and throwaway PR (FEAT-4 cases 1-2), owner for case 3 (the loop's App cannot approve) | the API test is pushed first, red because code owners and the setting are off | the review-from-code-owners setting is on (the console's word) and "cases done" |
| T3 | 3 | FEAT-6 text equals the approved text; a script case without a passing row shows `not enforced`; an owner case with no date shows `awaiting owner` | script | pushed before cases.py status exists | "cases done" |
| T4 | 4 | TEST-2 text equals the approved text; a test with no case mark is neither run nor counted under `LOOP_CASES_ONLY=1` | script for cases 1-2; case 3 waits for the owner's change (item 90): as drafted it runs locally, which breaks the owner's "no local tests" rule | pushed before regression_rows.py changes | TEST-2 case 3 stays red and unbuilt until the owner changes it |
| T5 | 5 | the who-writes-what table, as the owner approved, is under Where it runs on spec-FEAT.md, and the table of allowed run moments and checkers beside it equals the one generated from .loop/case-runs.tsv and .loop/case-checkers.tsv | owner (the owner reads it on the page) plus a script text-equal check of both tables | pushed before commit 2 | the owner's reading |
| T6 | 6 | `.github/CODEOWNERS` names the owner for every path in D4 and for itself; no workflow file mentions an App key | script for the file; owner for creating and installing the App steps | pushed before commit 3 | the owner places the key and installs the setting (their own step) |
| T7 | 7 | `cases.py notes` gives the one NOTE; `cases.py keep` drops unnamed rows; a fixture `regression.py run` under `LOOP_CASES_ONLY=1` skips an unnamed row; one test in dev/toy/test_owner_cases.py proves that a run moment not in .loop/case-runs.tsv and a checker not in .loop/case-checkers.tsv each fail the docs check | script | pushed before commit 5 | "cases done" for the rows that name owner cases |
| T8 | 8 | retired.tsv holds every old row and Tests row, readable; every Tests table is empty; the quick-checks scan step is skipped only with its guard line | script for the file and tables; owner for the owner steps (hooks and the machine-local scan hook) | pushed before commit 4 | the merge, for the guard lines |
| T9 | 9 | each of FEAT-2, FEAT-4, FEAT-6 and TEST-2 has an owner case and a row naming it, seen failing | script | red by design until the owner writes the cases | "cases done" |

The cases are fixed ("cases done", C4723), so the build writes the rows that name them, by python3 -I append, after the cases are copied onto the pages. The machinery tests (T1 to T9 above) name no owner case, so the pytest file also runs as a quick-checks step named "case machinery check", not as a counted test row; see the PENDING lines.

How each is seen failing first on GitHub: the commit that adds the test is pushed before the commit that adds the thing it tests; the run on that push is red; the next push is green. Both runs are named in the pull request body. No test is judged by an agent.

## Time limits (minutes)

- the case machinery check in quick-checks: 5
- the whole quick-checks job: 10 (unchanged)
- the throwaway pull request test: 5, in its own job in regression-pr.yml
- the regression-pr shard job: 45 (unchanged)
- one GitHub cycle (push, run, read result): at most 12
- the build: 752 active minutes from build to pull request (the Estimate line below)

## Size plan

| File | Today | Plan | After |
|---|---|---|---|
| docs.py | 20,226 | `import cases` (13 B) and `found += cases.notes(root)` (31 B), about 50 B; if the check does not pass, drop the comment on line 189 or 191 | about 20,276, under 20,480 |
| criteria.py | 19,972 | one condition and a lazy import, about 50 B, paid by trimming the `--tables` docstring lines (about 110 B) | about 19,910 |
| sections.py | 18,238 | one condition and a lazy import, about 40 B | about 18,280 |
| regression_rows.py | about 6.5 KB (measured at build) | two lines in `cells_of`, about 120 B | under 7 KB |
| cases.py | new | target 14,000, split `retire` out if it passes 17,000 | under 17,000 |
| test_owner_cases.py | new | the pytest source, one function per row (console C4697 P3) | under 20,480 |
| test-owner-cases.sh | new | thin runner, no cap like the Python scripts | under 2 KB |

`dev/package.py --static` (the size limits step of quick-checks) is the measurement on GitHub; the build also reads sizes with wc -c.

## Health checks that go red once the scans stop (A6)

From the docs read (How-to-use-Guardrails, spec-GUARD, spec-SCAN): the Security and privacy group's `private` and `scan-hook` checks (the DEL-9 guardrail), the Controls group (HLT-2: a guardrail that is off or broken), and GUARD-4's reading of secret scanning, push protection and the code owners file. They fail or warn once the private-name scan hook or the other scans stop. They are health.py's (T2), so this goal does not edit them. Issue text for T2, filed by a later step, not now:

> Title: health should read the retired list for guards that were turned off on purpose.
> v140-test-cases-mine-2 adds `.loop/retired.tsv`. A line of kind `guard` there means the owner switched that scan or hook off at delivery, kept so one deletion turns it back on. Please make the `private` and `scan-hook` checks (Security and privacy), the Controls group (HLT-2) and GUARD-4's reads treat a retired guard as set aside, not as broken, and show it as `retired`. The file format is `kind<TAB>id<TAB>source<TAB>date<TAB>text`. Nothing else changes.

## Build order for one night, in commits

Each commit leaves quick-checks readable; pushes are build-step checkpoints (a later brief), never before the plan is approved.

1. cases.py with `status`, `check`, `keep`, `names`, `notes`, `owner`; dev/toy/test_owner_cases.py with the pytest functions T1 to T9 and the thin runner test-owner-cases.sh (expected red); the quick-checks "case machinery check" step. Push: red. (150 min)
2. spec-FEAT.md: FEAT-2, FEAT-4, FEAT-6 and the who-writes-what table; spec-TEST.md: TEST-2; a Revisions line. Push: green for T1 to T5 text checks. (90 min)
3. `.github/CODEOWNERS` with the owner's account. Push: T6. (30 min)
4. `cases.py retire --write`: retired.tsv with every old row and every Tests row; the 34 pages' tables emptied; the two Touches pages' tables emptied; Tests.md regenerated. Push: T8. (110 min)
5. The calls: docs.py, sections.py, criteria.py, regression_rows.py. Push: T7. (120 min)
6. Workflows: regression-pr.yml (`LOOP_CASES_ONLY` and the throwaway PR job, see the PENDING) and quick-checks.yml (the guard gate). Push: T2, T8. (60 min)
7. Two more red-first cycles for anything still red, and the python3 -I append of rows that name cases, after "cases done". (110 min)
8. Owner steps in the pull request body (the App, the review setting, the machine-local scan hook, the Claude Code hooks, GitHub secret scanning and push protection), and the draft pull request. (40 min)
9. After the owner says "cases done": the final case text on the four pages, the rows that carry each case, each seen failing first on GitHub. (42 min)

Left for the owner: write the cases and mark each `script` or `owner` (item 90); create and install the App's key, the repository variable and the secret if they use one; turn on "require review from code owners" only on the console's word; the machine-local scan hook, the Claude Code hooks and GitHub's own secret scanning and push protection; approve the pull request.

Estimate: 752 active minutes from build to pull request

PENDING: console: may the throwaway pull request test (FEAT-4 cases 1-2) add `pull-requests: write` and `contents: write` to its one job in regression-pr.yml? It uses the workflow's own token, not the App, and the PR is opened, refused and closed. Recommended: yes, that job only.
PENDING: console: until the owner's cases exist, may the case machinery check run as a quick-checks step that names no owner case? TEST-2 says a test that carries out none is not run at delivery, so this is a check of the checker, not a counted test row. Recommended: yes.
PENDING: console: the per-case mapping of the 14 fixed cases to a single done line, and each case's Checked by value, come from the source file, which this step did not open; the build reads them from the copied pages. Recommended: accept.
