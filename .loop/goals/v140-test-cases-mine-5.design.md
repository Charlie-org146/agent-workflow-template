# Design: test cases come only from the owner (v140-test-cases-mine-5)

Idea step, condensed. Pinned at 9489c804a on origin/main 19f418f44. The nine done lines are frozen and unchanged. Every file outside Touches is a PENDING line (D6). No session writes a test case: the build writes test code only for a case the owner wrote (item 90). Until this goal's pull request merges with the owner's approval, every scan and hook stays on, this goal's own commits and pushes included.

Facts read from the repo that shape the design:
- spec-FEAT.md FEAT-2/4/6 and spec-TEST.md TEST-2 are the "now" texts; the Tests tables hold one row per test, `| ID | Test |`, with the requirement ID in the first cell. criteria.py reads that first cell (an unknown ID fails), so the first cell stays the requirement ID.
- There is no code owners file. `git ls-files .github/workflows` lists promote, quick-checks, regression-flaky, regression-pr, regression, release and row-times.tsv. `.githooks` holds nothing tracked. `.claude` holds one tracked file, settings.json (the Claude Code hook registration).
- quick-checks.yml's private-name step is an echo ("local only"); the scan itself is an untracked git hook on the machine (spec-SCAN), and gitleaks, GitHub push protection and secret scanning are "not in use yet" (spec-GUARD, spec-SCAN).
- regression-pr.yml runs `regression.py run L1 --reuse --tier goal` on every pull request; regression.yml runs the nightly/L2 set on main and on the schedule. Row format: id, level, command, goal (the requirement ID), seen_red, description, category, link.
- sections.py `confidence()` counts a requirement's tests as the rows whose `goal` field is one of its IDs.

## D1: how a test names an owner test case

- Case format (C4716): each owner test case is four lines: Given, When, Then, Checked by. The When line holds the run moment, a value from `.loop/case-runs.tsv`; there is no separate Runs line. The Checked by line holds a value from `.loop/case-checkers.tsv`. Values are written exactly as in the two files. Both files have the columns `value`, `meaning`, and only the owner changes them. Their four rows: case-runs.tsv has `before merge` and `daily on main`; case-checkers.tsv has `script` and `owner`. Nothing else.

- Case ID: the requirement ID plus `.c` and a number: `FEAT-2.c1`, `TEST-2.c3`. Numbers are never reused (the same rule as FEAT-3).
- On the page, a case is one row in the page's Tests table. The first cell stays the requirement ID (`FEAT-2`), so criteria.py needs no change. The second cell starts with the case ID in square brackets, then the case as given, when, then: `[FEAT-2.c1] Given a requirement with no case, when the docs check runs, then it shows as not checked.`
- Checked by (item 91): every case also carries its mark of who checks it, inside the same brackets after the case ID: `[FEAT-2.c1 script]` for a case a test carries out, or `[FEAT-2.c1 owner]` for a case the owner checks by hand. An owner-checked case gets the owner's latest check as a date in the same brackets, `[FEAT-2.c1 owner 2026-12-10]`; the owner adds or changes that date by editing the row, which needs the owner's own approving review like any change to the page (FEAT-4). A case with no mark is not met by either route.
- A case counts as the owner's because it is on a spec page on main: FEAT-4's code owners file makes every change to that page wait for the owner's approving review. cases.py never judges authorship.
- A regression row carries the case in its description, which starts `[FEAT-2.c1]` (several: `[FEAT-2.c1,FEAT-2.c2]`). The row's `goal` field stays the requirement ID. Only `script` cases have rows.
- A test script carries it as a first-comment line `# case: FEAT-2.c1`. `cases.py check` fails a row whose case ID is not a row on a spec page, or whose script lacks the `# case:` line. The test's expected result must equal the case's `then`: the toy compares the exact `then` text with the string the test asserts (the case text is the source).
- pytest marks (TEST-2) come later with pytest; today's tests are shell toys and python scripts, so the comment line is the mark.

## D2: set aside by selection, the retired list, empty Tests tables

- Selection. `cases.py keep ROWS` returns only rows whose description names an existing owner case. The delivery run applies it when `LOOP_CASES_ONLY=1` is set. regression-pr.yml sets that on its shard and tree steps (PENDING D6). regression.tsv is never rewritten: T1, T2 and v140-release-backlog-adoption append to it, and this goal appends with `python3 -I` only. A row that names no owner case is not run and not counted at delivery (a pull request or the merge queue); the schedule on main is unchanged unless the console says otherwise (PENDING D6).
- The call goes where rows are chosen: `active()` in regression_rows.py (imported by regression.py line 56). Files `regression_rows.py` and `regression.py` are PENDING; the plan step measures both with wc -c before any call.
- Counting: `sections.py confidence()` adds one condition so a row counts only if `cases.names(row)` is true. The same condition covers the FEAT-6 "not enforced" count.
- The retired list is one new file, `.loop/retired.tsv`. Line format, tab separated, first line a `#` header: `kind  id  source  date  text`.
  - kind `row`: id = the regression row id, source = `.loop/regression.tsv`, text = the row's eight fields joined with ` || ` (command included, so it stays runnable by hand).
  - kind `case`: id = the requirement ID, source = the spec page path, text = the old Tests table row.
  - kind `guard`: id = the guard's name, source = the file that runs it, text = what it does (D5).
  - date = 2026-12-09, the one-time step.
- It stays readable: plain TSV, one line per item, sorted by kind then id; `cases.py retired` prints it grouped, and the owner can borrow a line by copying its text into a case. Nothing is deleted: the regression.tsv rows and their seen_red stay where they are, and the retired list is the record that they are set aside.
- How every Tests table starts empty: `cases.py retire --write` moves each Tests table row on a spec page into retired.tsv (kind `case`) and leaves the table header with no rows. For the two pages in Touches (spec-FEAT.md, spec-TEST.md) this goal writes that itself; the other 34 spec pages are PENDING (D6). The generated Tests page is refreshed by `criteria.py render`, not edited.
- One-time: `cases.py retire` is run once by the build and refuses a second run (the retired.tsv header carries the date).

## D3: the docs check (done line 7)

- Enum check: the docs check fails a case whose run moment is not in `.loop/case-runs.tsv` or whose checker is not in `.loop/case-checkers.tsv`. There is no other fit rule. The table of allowed values on the Features page (under Where it runs, after the who-writes-what table) is generated from both files, not hand-written. The code owners file covers both files, so only the owner changes them and a new value needs the owner's approval.

- `cases.py notes ROOT` returns docs.py-style items. For every requirement with no owner case it adds to one NOTE line: `NOTE cases: N of M requirements not checked (no owner test case). List: cases.py status`. It is a NOTE, not a FINDING: right after the set-aside all 197 requirements are not checked, and a failing check would block every pull request.
- Met, by the mark of D1 (done lines 3 and 7): a `script` case is met by a passing test, that is a regression row naming it that passes on main (seen failing first). An `owner` case is met by the owner's latest check: the date in its brackets on the spec page on main. An `owner` case with no date is listed for the owner and does not count; once the owner adds the date and approves that change, it counts. The mark and its date are kept on the spec page row itself, nowhere else, so GitHub's code owner review is the only way to set them (no worker writes a check).
- `cases.py owner` prints the owner's list: every `owner` case with no date, ordered by requirement ID, and each dated one with its date, so the owner sees what waits for them.
- It is called once from docs.py `problems()` (one import and one line, about 70 bytes; docs.py has 254 bytes free). That call is a PENDING for the console.
- `cases.py status` prints each requirement with its case count and, per requirement, one of: `not checked` (no owner case), `case, no test` (a script case, no row names it), `awaiting owner` (an owner case with no date), `not enforced` (a script case whose row is not passing on main, or never seen red), or `met`. `cases.py check` is the stricter command: it exits 1 for a row naming a missing case, a case with no mark, or a script without its `# case:` line.
- A test that names no owner case is not counted: the sections.py condition in D2 and the selection in D2. The page-level word "not checked" on the Tests page is a render.py/criteria.py call; render.py has 82 bytes free and criteria.py 508, so it is a PENDING with a trim; the NOTE and `status` carry the meaning in this goal.

## D4: CODEOWNERS and the GitHub App

Exact lines of `.github/CODEOWNERS` (the owner login is the repo owner's account, read at build time from the origin URL, written here as `<login>`; `<at>` is the at-sign):

```
/docs/wiki/spec-*.md   <at><login>
/.loop/retired.tsv     <at><login>
/.loop/config.json     <at><login>
/.github/CODEOWNERS    <at><login>
<release briefs>       <at><login>
```

- The spec pages are the Features, Tests, Guards, Scan and the other pages named spec-*.md, with their Tests tables. The release brief path is found at build time with one `git ls-files` lookup, never guessed. The settings file is `.loop/config.json`. The owner's own change to CODEOWNERS also needs the owner (FEAT-4's third test), hence its own line.
- The build creates no app, key or identity and changes no GitHub setting. It writes the file and the owner's steps. The steps (in the pull request body, and the owner's own file github-app-setup-steps.md Part 2 stays authoritative; I did not read it):
  1. Create a GitHub App for the loop, with only: contents write, pull requests write, issues write, checks read. No review permission.
  2. Install it on this repository only. Note its App ID.
  3. Put the App ID in a repository variable (design name `LOOP_APP_ID`) and the private key in an Actions secret (design name `LOOP_APP_KEY`). The owner places the key. No session reads, prints or moves it.
  4. Only after the loop opens pull requests as the App, turn on "require review from code owners" in the branch ruleset.
- Where the token comes from: a workflow step mints an installation token from the App ID and key at run time (the adopted GitHub action for it), and `gh` uses it. Nothing in this goal's files references `LOOP_APP_ID` or `LOOP_APP_KEY`; the design does not assume the secret exists, and today every workflow keeps `github.token`.
- Order matters, and it is a risk for the owner: the loop opens pull requests through gh as the owner's account, and a pull request's author cannot approve their own. With code-owner review on and the author still the owner, no change to a spec page could merge. So step 4 comes after step 3, and until then FEAT-4 is enforced by rule and by the docs check only (the Features page already says this).

## D5: the scans and guard hooks

Named in the docs read, and who owns each:

| Item | Where it lives | Kind | Stops at delivery by |
|---|---|---|---|
| Private-name scan, local hook | an untracked git hook on the machine (spec-SCAN) | not the repo's: a machine file | owner step: the owner moves the hook aside, so one move turns it back on. A worker never opens or edits it. |
| Private-name scan step in quick-checks.yml | tracked workflow, an echo only | the repo's own | PENDING quick-checks.yml: the step runs only while `.loop/retired.tsv` has no `guard` line for it; it is a no-op today. |
| Secret scan with gitleaks, pre-commit | named "not in use yet" in spec-SCAN and spec-GUARD | not running | nothing to stop; recorded as a `guard` line so it never starts by accident. |
| GitHub secret scanning and push protection | GitHub repo settings, off per spec-GUARD | a GitHub setting | owner step if it is on; this goal changes no GitHub setting. |
| Claude Code guard hooks | `.claude/settings.json` (hook registration) | Claude Code hook or setting | owner step: no worker edits it, and I did not read it. The owner removes or comments the entries; one change puts them back. |
| GUARD-3 flag job in quick-checks.yml | tracked workflow job | the repo's own | PENDING quick-checks.yml: the job's `if` adds a check of retired.tsv. |
| `govern_hook`, `leak_prefixes`, `scan-hook` health check | config.json (T1), health.py (T2) | other goals' files | PENDING: health.py's `scan-hook` and `private` checks must read retired.tsv or health goes red when the scans stop; config.json untouched. |

- Each of the repo's own is "kept": a `guard` line in retired.tsv is the switch. Delete the line and the step runs again. One change.
- Until the merge, no `guard` line exists in main, so every scan and hook stays on; this goal's own pushes stay scanned.
- The build writes the `guard` lines only for items that exist as tracked, repo-run steps (the two quick-checks.yml items); the rest are owner steps listed in the pull request.

## D6: PENDING files, each with its one-line change

- The other 34 spec pages (docs/wiki/spec-*.md except spec-FEAT.md and spec-TEST.md): empty each Tests table, rows to retired.tsv; and docs/wiki/Tests.md regenerated by `criteria.py render`.
- regression_rows.py `active()`: one call to `cases.keep` under `LOOP_CASES_ONLY=1`. regression.py: no change unless the choke point is elsewhere (measure first).
- regression-pr.yml: set `LOOP_CASES_ONLY=1` on the shard and tree run steps.
- regression.yml: no change by this design (set-aside is at delivery). Question for the console below.
- quick-checks.yml: gate the private-name step and the flag job on retired.tsv.
- `.claude/settings.json` (hook registration): owner step, not edited.
- docs.py: `import cases` and one NOTE call in `problems()`.
- sections.py: one condition in `confidence()`.
- render.py, criteria.py: one call to show "not checked" on the Tests page; both near the cap, so a trim pays for it.
- health.py (T2) and config.json (T1): `scan-hook` and `private` checks read retired.tsv; no edit by this goal.
- merge.py, review.py, the goal tool's pr route, Principles.md: not read; the plan step greps for readers of the Tests rows and names any as PENDING. None is assumed.

## D7: each done line's test row

All rows are in `dev/toy/test-owner-cases.sh`, one function per done line, ids `owner-cases-1` to `owner-cases-9`, level `draft` until an owner case names them, goal = the requirement ID, seen red locally with `regression.py red ID --break CMD`, and on GitHub in a later brief by pushing the stub red first. Lines 1-4 and 9 wait on the owner's cases; the build writes no test code for them until the case exists.

| Line | Row | What it checks (fixture, in a temporary repo) | State until the owner writes a case |
|---|---|---|---|
| 1 FEAT-2 text | owner-cases-1 | spec-FEAT.md FEAT-2 equals the approved text, at most 60 words | red: no case yet |
| 2 FEAT-4 text | owner-cases-2 | same for FEAT-4 | red |
| 3 FEAT-6 text | owner-cases-3 | same for FEAT-6 | red |
| 4 TEST-2 text | owner-cases-4 | same for TEST-2 | red |
| 5 table | owner-cases-5 | the who-writes-what table sits under Where it runs, as approved | draft |
| 6 CODEOWNERS | owner-cases-6 | the file names the owner for each path in D4, and a pull request path outside them is not covered | draft |
| 7 docs check | owner-cases-7 | a requirement with no case gives the NOTE; a row naming no case is not kept | draft |
| 8 set aside | owner-cases-8 | retired.tsv holds every old row and Tests row, readable, and the Tests tables are empty | draft |
| 9 cases and tests | owner-cases-9 | each of the four requirements has an owner case and a row naming it | red: owner item 90 |

The machinery rows (5-8) use fixture cases in a temporary repo, so by D2 they name no owner case on a spec page and would be set aside at delivery. They flip to level `land` as soon as the owner writes a case that names them, or one of the four cases is `[TEST-2.c1]`-style and carried by the same toy. This is a PENDING for the owner.

## D8: size plan

- cases.py is new: target at most 14,000 bytes (cap 20,480): parse Tests tables and case IDs, `status`, `check`, `keep`, `names`, `notes`, `retire`, `retired`. If it passes 17,000 bytes at build, split `retire` into retire.py.
- docs.py (20,226): plus about 70 bytes, 254 free, paid for by shortening one comment if needed.
- sections.py (18,238): plus about 60 bytes, 2,242 free.
- criteria.py (19,972, 508 free) and render.py (20,398, 82 free): untouched by this goal; the page-word call is a PENDING with a trim.
- regression.py (19,134, 1,346 free) and regression_rows.py (size unmeasured): one call of about 80 bytes; the plan step measures.
- The toy script is a shell file, not capped like the Python scripts.

## D9: build order for one night, in commits

1. cases.py with `status`, `check`, `keep`, `names`, `notes`, and the toy test-owner-cases.sh with its draft rows (python3 -I appends to regression.tsv).
2. spec-FEAT.md: FEAT-2, FEAT-4, FEAT-6 as approved, and the who-writes-what table under Where it runs. spec-TEST.md: TEST-2 as approved.
3. `.github/CODEOWNERS`.
4. `cases.py retire --write`: retired.tsv with the old rows and the two pages' Tests rows, those tables emptied.
5. Console-approved calls: docs.py, sections.py, regression_rows.py, and the four workflow and page edits that the console clears by file name.
6. Owner steps text in the pull request body. The pull request opens as a draft.

Left for the owner: write the cases (item 90); create the App, place its key and variable; turn on "require review from code owners" after the App; GitHub secret scanning and push protection; the Claude Code hooks and the machine-local scan hook; read and approve the pull request.

## Console answers (C4676)

C4697 (plan answers) stand; see the plan.

- A1 YES: the docs.py import plus one NOTE line, paid by its own comment trim; one condition in sections.py confidence().
- A2 YES: regression_rows.py active() for LOOP_CASES_ONLY=1, and the env line in regression-pr.yml. The plan reads regression_rows.py first.
- A3 YES: the quick-checks.yml gate on a guard line in .loop/retired.tsv. It follows the owner's "off" and is effective only on merge; one line turns it back on.
- A4 YES: the other 34 pages' Tests tables move whole into .loop/retired.tsv by script, and no other page text changes. Tests.md is regenerated by the tool.
- A5: criteria.py (508 B free), not render.py, paid by its own trim.
- A6 NO edit to health.py (T2's) or config.json. The plan names the health checks that go red once the scans stop, plus one issue for T2. If health is a merge gate, that is a PENDING with the evidence.
- A7: regression.yml's scheduled run stays unchanged.
- A8: CODEOWNERS names jcl2018, confirmed by the owner (C4678). The App exists already (charlie-agent-loop, App ID 6130545, installation 190790618; installed permissions: actions, contents, issues, pull_requests and workflows write; organization_projects write; metadata read). The review-from-code-owners setting comes only on the console's word.
- A9: the owner's 11 DRAFT cases count only after "cases done". Map them: FEAT-2 cases 1-3 to done lines 7 and 1; FEAT-4 cases 1-3 to done lines 6 and 2; FEAT-6 cases 1-2 to done lines 3 and 7; TEST-2 cases 1-3 to done lines 4, 7 and 8.
- Flags: the owner places the key (an Actions secret is acceptable as the owner's own step), its tests stay red until it exists, and nothing assumes it. The installed permissions win. All 48 Touches are frozen in this goal.
