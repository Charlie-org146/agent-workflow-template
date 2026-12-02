# Evidence: v110-after-untested-proof (task 21 goal 1)

## Status (read this first; the sections below are a log, oldest first)

- Done line 1: accepted by operation-top TD2989 (11-28), console C452, on the push-run reading under C351. Push runs were read, not a scheduled run; the local half's one failed row is unnamed.
- Done line 2: NOT fully met. Rows red in main's run 46788446261 (79c700d87), and the commit that broke each (the baseline passed in the scheduled run 46167793301 at ab24021ef):

| row | issue | breaking commit |
|---|---|---|
| no-done-line-refused, scripts-no-hang, home-guard-catches-leak | #6041, #6043, #6044 | 993f9dcb2 (adds email_model.py and page_send.py without the no-prompt guard) |
| publish-tables-regen | #5976 | 3c31fa075 (feature_pages() skips the generated-page check; other hunks of it not ruled out) |
| cut-fails-checks | #5975 | cause unknown (follow-up dlf v110-after-untested-proof-other-1) |
| cut-complete | #6045 | cause unknown; its one alone run on clean main waits for swap under 85% |
| lanes-trace-nightly | #6042 | not applicable (the row did not exist at ab24021ef) |

- The older DEL-10 reds (memline.py and other scripts) were fixed by afd3c8caf; the 993f9dcb2 break is a second, later one.
- Done line 3: met (docs.py check on main 00a06a49: DOCS OK: 22 pages).
- The cause comments are posted on six issues by operation-mac (links in 'The comments as posted').

Glossary: **row** = one regression test row of .loop/regression.tsv. **red / FAIL** = it failed in the run. **KNOWN** = failing but on the tree's known list. **SKIPPED** = not run in CI (machine-bound). **BASELINE UNKNOWN** = no result for ab24021ef was read. **cause unknown** = no commit is named for it, only candidates.

Facts only. Sources: GitHub run 46200263921 (workflow regression, push at 14437c760, completed, conclusion failure, read with `gh run view --log-failed`), the committed record `.loop/regression-runs.tsv` at ab24021ef, and `git log ab24021ef..14437c760` over the files each row's command and toy name. No row was run for this table and no row was run on ab24021ef.

## Done line 1: the GitHub half

> Old section (written for runs 46200263921 to 46211609760). Done line 1's acceptance is cited in the Status block above; main's run 46788446261 is read below.

- Run 46200263921 (14437c760): completed, failure, **44 red rows** (list below); the 44 match the count operation-mac gave. 14437c760 contains the merges of tasks 20, 3 and 16 (the production gate, #5966) on top of ab24021ef.
- Run 46204016522 is a FINISHED full push run at 71ee5f1bb, conclusion failure, not the proof (TD2955); the run to read covers 3c31fa075: push run 46206233855, or the first run finishing at 3c31fa075 or later (as relayed by operation-mac; the later read of 46206233855 is below).
- Read later, summary and failed-job log: run 46206233855 (push at 3c31fa075): failure; 714 passed, 25 failed, 28 known, 16 skipped of 783. Also run 46211609760 (push at 8f5d73ee0): failure; 715 passed, 25 failed, 28 known, 16 skipped of 784. Both are push runs, not scheduled runs.
- In both, 4 rows did not run (out of job time) and are not green: toy-leak-merge-where, orv-checks-stay, spec-old-ids-resolve, mem-start-line-held.
- The local half ran once, dry, on 577f1ee46 (its main part is 3c31fa075): `regression.py run --ids` with the 12 skips rows other than codex-key-commands ("not run: live Codex"): `RESULT 9 passed (0 reused), 2 known, 1 failed, 0 unproven`. After merging 8f5d73ee0 (7ea252b78), `run --ids ls-narrow-triggers`: `RESULT 1 passed (0 reused), 0 known, 0 failed, 0 unproven`. Both are partial runs of those rows. Swap peak 86.2% (first), 85.0% (second); lowest free memory sampled 40% and 39%; free_gb not logged.
- Accepted for done line 1 (TD2989, operation-top's decisions log, 11-28; confirmed by console C452; the push-run reading is C351): the two push runs, under C351 (a push run is named when there is no scheduled one); the 4 rows that did not run, named above; codex-key-commands not run live; the skips run as it is (made before the 8f5d73ee0 merge); plus the ls-narrow-triggers rerun after that merge.

## Done line 2: red rows, their baseline and candidate commits

> Old section (44 red rows of run 46200263921, cause unknown for all). Superseded for the rows red now by 'Done line 2: the commit per row' and 'evidence step 2' below.

Baseline = the row's status in `.loop/regression-runs.tsv` at ab24021ef (status, date, commit the record was made at). Candidates = commits in ab24021ef..14437c760 that touch a file the row's command or its toy's `# reads:` line names. **A candidate is not a blame**: no diff was read row by row, so every row is listed as cause unknown with its candidates; no issue is drafted from this table until operation-mac and top agree the list.

| row | job | baseline at ab24021ef | candidate commits (count; first two) |
|---|---|---|---|
| adopt-set-1 | regression (5) | PASS 2026-11-27 4495d93d3902 | 12; 14437c760 / 97cb6e2fc |
| adopt-set-3 | regression (6) | PASS 2026-11-27 c739d0b8dcfa | 12; 14437c760 / 97cb6e2fc |
| adopt-set-5 | regression (7) | PASS 2026-11-27  | 12; 14437c760 / 97cb6e2fc |
| aut-email-file | regression (12) | PASS 2026-11-27 dd00f2364c17 | 12; 14437c760 / 97cb6e2fc |
| cover-claim | regression (7) | PASS 2026-11-27 dd00f2364c17 | 7; 14437c760 / 97cb6e2fc |
| cover-lane | regression (11) | PASS 2026-11-27 dd00f2364c17 | 7; 14437c760 / 97cb6e2fc |
| cut-fails-checks | regression (4) | PASS 2026-11-25  | 5; 14437c760 / 97cb6e2fc |
| docs-import-rows-pass | regression (7) | PASS 2026-11-27  | 4; 97cb6e2fc / f7b10631a |
| docs-v2-repo-passes | regression (9) | PASS 2026-11-25  | 0; no commit touches its files |
| gap-floor-default-3 | regression (8) | absent | 9; 14437c760 / 97cb6e2fc |
| grd2-limits-in-settings | regression (0) | PASS 2026-11-25  | 9; 14437c760 / 97cb6e2fc |
| grd2-time-stop | regression (15) | PASS 2026-11-25  | 9; 14437c760 / 97cb6e2fc |
| hands-off-fallback | regression (10) | absent | 4; 14437c760 / 92a21248a |
| held-all | regression (12) | PASS 2026-11-27  | 5; 14437c760 / 97cb6e2fc |
| home-guard-catches-leak | regression (14) | PASS 2026-11-27 f193b2c55f09 | 12; 14437c760 / 97cb6e2fc |
| lvl-l1-cover | regression (3) | PASS 2026-11-27  | 6; 14437c760 / 97cb6e2fc |
| lvl-l1-pin | regression (7) | PASS 2026-11-27 dd00f2364c17 | 6; 14437c760 / 97cb6e2fc |
| lvl-l1-select | regression (2) | PASS 2026-11-27  | 6; 14437c760 / 97cb6e2fc |
| lvl-table-refused | regression (8) | PASS 2026-11-27 dd00f2364c17 | 4; 97cb6e2fc / f7b10631a |
| make-room-3-package | regression (9) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| make-room-b-3-package | regression (12) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| no-done-line-refused | regression (0) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| package-caps-held | regression (11) | PASS 2026-11-27  | 0; no commit touches its files |
| package-gate-head | regression (7) | PASS 2026-11-27  | 12; 14437c760 / 97cb6e2fc |
| package-passes | regression (8) | PASS 2026-11-27  | 0; no commit touches its files |
| package-passes-3800 | regression (8) | PASS 2026-11-27  | 0; no commit touches its files |
| package-static-toy | regression (14) | PASS 2026-11-27  | 0; no commit touches its files |
| pkg-secret-print-4-sizes | regression (6) | PASS 2026-11-26  | 0; no commit touches its files |
| plan-sizes | regression (14) | PASS 2026-11-28 79f6c702350f | 7; 14437c760 / 97cb6e2fc |
| pods-size | regression (4) | PASS 2026-11-28 fd5599b01a7c | 12; 14437c760 / 97cb6e2fc |
| rel-ci-release | regression (12) | PASS 2026-11-24  | 3; 14437c760 / f7b10631a |
| release-fix-pr-releases | regression (11) | absent | 1; 14437c760 |
| release-hold-red | regression (6) | PASS 2026-11-24  | 1; 14437c760 |
| release-static-rules | regression (13) | PASS 2026-11-27  | 0; no commit touches its files |
| review-findings-skill-lines | regression (10) | PASS 2026-11-26  | 0; no commit touches its files |
| rows-pr-full | regression (7) | PASS 2026-11-27 52a3f45b7e8e | 5; 14437c760 / 97cb6e2fc |
| settings-default-row | regression (7) | PASS 2026-11-26  | 7; 14437c760 / 97cb6e2fc |
| settings-overridden | regression (6) | PASS 2026-11-26  | 7; 14437c760 / 97cb6e2fc |
| settings-reference-fresh | regression (6) | PASS 2026-11-27  | 3; 14437c760 / 148437e9a |
| settings-render-fresh | regression (4) | PASS 2026-11-25  | 0; no commit touches its files |
| setup-fit | regression (15) | PASS 2026-11-28 79f6c702350f | 12; 14437c760 / 97cb6e2fc |
| shard-balance | regression (0) | PASS 2026-11-27 69ecadfa7770 | 5; 14437c760 / 97cb6e2fc |
| sync-check-preview | regression (14) | PASS 2026-11-27 4495d93d3902 | 15; 14437c760 / 97cb6e2fc |
| trim-package-98 | regression (4) | PASS 2026-11-26  | 12; 14437c760 / 97cb6e2fc |

- Baseline PASS recorded: 41 rows. Baseline absent (BASELINE UNKNOWN, no issue): gap-floor-default-3, hands-off-fallback, release-fix-pr-releases.
- Rows with no commit touching their files (flaky, environment-bound or a file the row reads that this method does not see; listed as CAUSE UNKNOWN): docs-v2-repo-passes, package-caps-held, package-passes, package-passes-3800, package-static-toy, pkg-secret-print-4-sizes, release-static-rules, review-findings-skill-lines, settings-render-fresh.
- Memory floor: this GitHub run has no free_gb tag; a row red on a runner is not tagged.

## Done line 3: the docs check


> Old section (docs check on older mains). Superseded by 'Done line 3: the docs check on clean main 00a06a49' below: met.
`python3 skills/workflow-docs/scripts/docs.py check` on this tree (main at 71ee5f1bb plus this goal's plan file; run before this evidence file was written), exit 0:

```
DOCS OK: 22 pages
```

No finding: no stale page, no format or link finding. (Nothing from this goal's own files.)

Rerun (TD2989) of the same command at head 50c1aca5688c108e1d27ad8aa5e64fac15a68195, which differs from main 8f5d73ee0 only in this goal's three files under .loop/goals (`git diff --name-only 8f5d73ee0 50c1aca56` lists exactly those three), exit 0, whole output:

```
NOTE: docs/wiki/Principles.md: front door kept as it is, owner o1108
SPEC 34 pages, 182 IDs, 19 pointer pages: Automation, Autonomous-sizing, Cheap-checks, Check-in-and-board, Checks-by-size, Deliver-first, Delivery, Documentation, Fast-checks, Guardrails, Health, Integrations, Machines, Monitoring, Operation, Regression, Release, Setup, Task-first
DOCS OK: 22 pages
```

It reports no stale page and no finding; it prints the one NOTE line above (docs/wiki/Principles.md).

## The agreed red list (54 rows; TD2986, TD2987, TD2988)

> Old section (red in runs 46206233855 and 46211609760). Its 'NONE FILED' and open-issue columns are superseded by the issues listed in the Status block.

'red in' is run 46206233855 / run 46211609760. 'real red' means red in both runs with a PASS in the ab24021ef record (a record, not a run); no cause or blame is established. A KNOWN row's reason is the tree's known list and was not re-checked. Open-issue matches come from one list of 548 open issues (title 'Regression: <id>' or the row's marker); closed issues were not searched.

Groups, as top set them: (a) 7 rows, likely, unproven: task 20's QUICK-5 PR-selection change (#5965). The output lines read do not themselves name it, and lvl-l1-select shows a timeout. No separate issues; re-check after task 23. (b) 3 rows, likely, unproven: task 3's memline.py; all three print a DEL-10 line naming it; #5765 is related. (c) 2 rows, FileNotFoundError; no path in the lines matched; cause unknown.

Issues: NONE FILED by this goal. The 3 baseline-unknown rows get no issue (the plan). The 7 KNOWN rows without an issue get none here. #4061 (ls-narrow-triggers) stays open. Filing for the other rows moves to task 21 goal 2.

For task 21 goal 2: file the issues; find why the CI job printed 'WOULD gh issue create' and opened none (once CI files them itself they are marked and close on their own); the 7 KNOWN rows without an issue; the 4 rows that did not run; package-rows-tracked (PASS on the Mac, the tool says FIXED: remove it from the known list).

| # | row | where | red in | baseline at ab24021ef | cause class | first matching output line or known-list reason | group | existing open issue |
|---|---|---|---|---|---|---|---|---|
| 1 | aut-email-file | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: schedule | - | NONE |
| 2 | cover-claim | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: the PR text names L1, says pending GitHub execution, lists both sets and an estimate | (a) likely, unproven: task 20 QUICK-5 PR selection (#5965); NO separate issue; re-check after task 23 | NONE |
| 3 | cover-lane | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: a row left unrun by a narrowed run stays local, never planned as reused | (a) likely, unproven: task 20 QUICK-5 PR selection (#5965); NO separate issue; re-check after task 23 | NONE |
| 4 | cut-fails-checks | main CI | yes/yes | PASS 2026-11-25 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | 1 FAILED | - | NONE |
| 5 | gap-floor-default-3 | main CI | yes/yes | none | baseline unknown: no PASS record at ab24021ef (no issue per the plan); cause unknown | FAIL lvl-table-refused | - | NONE |
| 6 | grd2-limits-in-settings | main CI | yes/yes | PASS 2026-11-25 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FileNotFoundError: [Errno 2] No such file or directory | (c) FileNotFoundError, one group; cause unknown | NONE |
| 7 | grd2-time-stop | main CI | yes/yes | PASS 2026-11-25 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FileNotFoundError: [Errno 2] No such file or directory | (c) FileNotFoundError, one group; cause unknown | NONE |
| 8 | hands-off-fallback | main CI | yes/yes | none | baseline unknown: no PASS record at ab24021ef (no issue per the plan); cause unknown | TypeError: round_with.<locals>.<lambda>() takes 1 positional argument but 2 were given | - | NONE |
| 9 | held-all | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: a pool entry with no run counts against parallel | - | NONE |
| 10 | home-guard-catches-leak | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL DEL-10: /home/runner/work/agent-workflow-template/agent-workflow-template/skills/workflow-regression/scripts/memline.py starts processes without  | (b) likely, unproven: task 3 memline.py (C410's log); ONE issue for the cause | NONE (title also names it, not confirmed as its issue: #5765) |
| 11 | lvl-l1-cover | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: line 2: the cover claims the L1 row; the L0 row and the L2 row L1 leaves out run locally; no private row is added | (a) likely, unproven: task 20 QUICK-5 PR selection (#5965); NO separate issue; re-check after task 23 | NONE |
| 12 | lvl-l1-pin | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: the cover refuses a workflow with a changed shard budget | (a) likely, unproven: task 20 QUICK-5 PR selection (#5965); NO separate issue; re-check after task 23 | NONE |
| 13 | lvl-l1-select | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown; output shows a timeout, load not ruled out | processes at the timeout: | (a) likely, unproven: task 20 QUICK-5 PR selection (#5965); NO separate issue; re-check after task 23 | NONE |
| 14 | lvl-table-refused | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: an L0 row stays on the local lane | (a) likely, unproven: task 20 QUICK-5 PR selection (#5965); NO separate issue; re-check after task 23 | NONE |
| 15 | no-done-line-refused | main CI | yes/yes | PASS 2026-11-28 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL DEL-10: /home/runner/work/agent-workflow-template/agent-workflow-template/skills/workflow-regression/scripts/memline.py starts processes without  | (b) likely, unproven: task 3 memline.py (C410's log); ONE issue for the cause | NONE |
| 16 | publish-tables-regen | main CI | yes/yes | PASS 2026-11-13 | real red: red in both runs, record says PASS at ab24021ef; cause unknown; not in the 14437c760 table | FAIL: setup: a corrupted Tests page is STALE Tests | - | NONE |
| 17 | release-fix-pr-releases | main CI | yes/yes | none | baseline unknown: no PASS record at ab24021ef (no issue per the plan); cause unknown | FAIL: an open main-red issue: the job prints held: main red (#12) and sets held=1, ending green | - | NONE |
| 18 | release-hold-red | main CI | yes/yes | PASS 2026-11-24 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: the hold step is the first step of the release job | - | NONE |
| 19 | rows-pr-full | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL cover-claim | (a) likely, unproven: task 20 QUICK-5 PR selection (#5965); NO separate issue; re-check after task 23 | NONE |
| 20 | scripts-no-hang | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown; not in the 14437c760 table | FAIL DEL-10: /home/runner/work/agent-workflow-template/agent-workflow-template/skills/workflow-regression/scripts/memline.py starts processes without  | (b) likely, unproven: task 3 memline.py (C410's log); ONE issue for the cause | NONE |
| 21 | settings-default-row | main CI | yes/yes | PASS 2026-11-26 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL: overridden rows: 2: 88 | - | NONE |
| 22 | settings-overridden | main CI | yes/yes | PASS 2026-11-26 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | 3 FAILED | - | NONE |
| 23 | settings-reference-fresh | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown | FAIL release-hold-red | - | NONE |
| 24 | skill-size-116 | main CI | yes/yes | PASS 2026-11-27 | real red: red in both runs, record says PASS at ab24021ef; cause unknown; not in the 14437c760 table | skills/workflow-regression/scripts/regression.py: primitives: path_of is not defined in both files. fix: copy it unchanged | - | NONE |
| 25 | task-first-3 | main CI | yes/yes | PASS 2026-11-25 | real red: red in both runs, record says PASS at ab24021ef; cause unknown; output shows a timeout, load not ruled out; not in the 14437c760 table | processes at the timeout: | - | NONE |
| 26 | apply-rerender-blocks | main CI | yes/yes | - | known list (#4993) | fails on main since v1.0.96; fixed by kept-reds-2; see #4993 | - | #4993 |
| 27 | defect-categories | main CI | yes/yes | - | known list (#5774) | fails on main (order-dependent: runs after a row writes regression-runs.tsv); known until its fix right after the v1.1.0 cut, see #5774 (owner o760) | - | NONE (title also names it, not confirmed as its issue: #5774) |
| 28 | del9-scan-sites | main CI | yes/yes | - | known list (#4129) | fails on main since v1.0.91; see #4129 | - | #4129 |
| 29 | doc19-readme-links | main CI | yes/yes | - | known list (#4992) | fails on main since v1.0.93; see #4992 | - | #4992 |
| 30 | entry-committed-config | main CI | yes/yes | - | known list (#5352) | fails on main since v1.0.100; fixed by kept-reds-5; see #5352 | - | NONE |
| 31 | format-frontdoor | main CI | yes/yes | - | known list (#5382) | fails on main since v1.0.109; fixed by principle-8-readme; see #5382 | - | #5382 (title also names it, not confirmed as its issue: #4961) |
| 32 | guards-resume | main CI | yes/yes | - | known list (#4104) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4104 | - | #4104 |
| 33 | hlt2-twelve-groups | main CI | yes/yes | - | known list (#5326) | fails on main since v1.0.100; see #5326 | - | #5326 |
| 34 | lane-messages-table | main CI | yes/yes | - | known list (#4091) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4091 | - | #4091 |
| 35 | lanes-trace | main CI | yes/yes | - | known list (#4153) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4153 | - | #4153 (title also names it, not confirmed as its issue: #5693, #5868) |
| 36 | lanes-trace-check | main CI | yes/yes | - | known list (#4097) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4097 | - | #4097 |
| 37 | merge-guard-base-head | main CI | yes/yes | - | known list (#4113) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4113 | - | #4113 |
| 38 | migration-robustness | main CI | yes/yes | - | known list (#5323) | fails on main since v1.0.100; see #5323 | - | #5323 |
| 39 | plan-cache-key | main CI | yes/yes | - | known list (#5372) | fails on main since v1.0.107; fixed by kept-reds-5; see #5372 | - | #5372 |
| 40 | prd-repo-green | main CI | yes/yes | - | known list (no issue number) | fails on clean main since v0.27.17; fixed by package-cap-3 | - | NONE |
| 41 | reg2-wording | main CI | yes/yes | - | known list (no issue number) | its requirement text is on no spec page (task-end item 21, console C64 (TD2533)); known until the owner settles it at task end: bring the rule back in | - | NONE |
| 42 | rel-major-refused | main CI | yes/yes | - | known list (#5796) | fails on clean main: test-release-gate.py major finds the Release page without REL-3, REL-12 and REL-13 (its size check was retired by principle 5, o9 | - | NONE (title also names it, not confirmed as its issue: #5796) |
| 43 | reply-hook-blocks | main CI | yes/yes | - | known list (#4549) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4549 | - | #4549 |
| 44 | repo-narrow-178 | main CI | yes/yes | - | known list (#4090) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4090 | - | #4090 |
| 45 | runbook-registry | main CI | yes/yes | - | known list (#5343) | red on main 427590d4: test-runbook.sh fails 'the same routine passes once its page carries the runbook' and 'with no registry file the check still pas | - | NONE |
| 46 | setup-no-milestone-step | main CI | yes/yes | - | known list (#5312) | fails on main since v1.0.99; see #5312 | - | #5312 |
| 47 | size-140 | main CI | yes/yes | - | known list (#5933) | fails on clean main since v0.27.17: docs.py imports back sources from counting.py, which the case's moved-names list does not name (split-check.py nam | - | NONE (title also names it, not confirmed as its issue: #5933) |
| 48 | st-union-contexts | main CI | yes/yes | - | known list (#4258) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4258 | - | #4258 |
| 49 | stale-code-page-reviewed | main CI | yes/yes | - | known list (#5368) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #5368 | - | #5368 |
| 50 | toy-no-leftovers | main CI | yes/yes | - | known list (#4092) | fails on main since v1.0.72 or earlier (unverified: v1.0.72 is the oldest run checked); see #4092 | - | #4092 |
| 51 | who-merges-report | main CI | yes/yes | - | known list (#5299) | fails on main since v1.0.94; see #5299 | - | #5299 |
| 52 | ls-judge-login | Mac skips run (3c31fa075 tree); CI skips it | - | - | known #5343 (known list) | red on main f3a20557: test-local-schedule.sh judge fails 'the default judge_command grants no tools (--tools "")'; see #5343 | - | #4096 |
| 53 | ls-size-budget | Mac skips run (3c31fa075 tree); CI skips it | - | - | known #5343 (known list) | red on this Mac at f7f86150d: test-local-schedule.sh scheduledrule fails 'a leftover health.yml is a WARN naming git rm' (its size case was retired by | - | #4139 |
| 54 | ls-narrow-triggers | Mac skips run; CI skips it | - | - | fixed on main | red at 3c31fa075, fixed on main by #5970 (8f5d73ee0) | - | #4061 |

## Main's full run 46788446261, read against the agreed red list (plan step 2)

Source: GitHub run 46788446261 (push at 79c700d873a9f916087a62da7aee4ccb9fea2b82 = 79c700d87), completed, conclusion failure, read with `gh run view --json` and `gh run view --log-failed` (read-only; the log copy stays outside the repo). Its summary job prints: `## Regression: 828 passed, 7 failed, 28 known, 12 skipped of 875, in 41m 48s`. Failed jobs: regression (0), (2), (8), (10), (14), matrix-smoke, summary. A push run, not a scheduled run (C351). Each row's result below is its `Last result` cell in that summary table. Row issues #6041 to #6045 were filed or kept by github-actions with the regression marker (as relayed by operation-top and operation-mac) and are not read or changed here.

### The 54 rows of the agreed red list against this run

| result in run 46788446261 | rows | names |
|---|---|---|
| PASS (fixed since the two older runs, or flaky: not told apart here) | 18 | aut-email-file, cover-claim, cover-lane, gap-floor-default-3, grd2-limits-in-settings, grd2-time-stop, hands-off-fallback, held-all, lvl-l1-cover, lvl-l1-pin, lvl-l1-select, lvl-table-refused, rows-pr-full, settings-default-row, settings-overridden, settings-reference-fresh, skill-size-116, task-first-3 |
| FAIL (still red) | 5 | cut-fails-checks, home-guard-catches-leak, no-done-line-refused, publish-tables-regen, scripts-no-hang |
| KNOWN (the tree's known list; reason not re-checked) | 26 | apply-rerender-blocks, defect-categories, del9-scan-sites, doc19-readme-links, entry-committed-config, format-frontdoor, guards-resume, hlt2-twelve-groups, lane-messages-table, lanes-trace, lanes-trace-check, merge-guard-base-head, migration-robustness, plan-cache-key, prd-repo-green, reg2-wording, rel-major-refused, reply-hook-blocks, repo-narrow-178, runbook-registry, setup-no-milestone-step, size-140, st-union-contexts, stale-code-page-reviewed, toy-no-leftovers, who-merges-report |
| SKIPPED (CI skips it; machine-bound rows, not proven here) | 3 | ls-judge-login, ls-size-budget, ls-narrow-triggers |
| absent from the summary: the rows were retired by commit a22763a69 ("Retire release-hold-red and release-fix-pr-releases", console C607), so they are not red, not run | 2 | release-fix-pr-releases, release-hold-red |

18 + 5 + 26 + 3 + 2 = 54.

### Red in this run and not on the agreed list

2 rows: **cut-complete** (regression (10)) and **lanes-trace-nightly** (regression (2)). Their baseline at ab24021ef was not read here: BASELINE UNKNOWN, no issue from this goal. The other failures name the same 5 rows listed above plus these 2: 7 FAIL in all.

### The 4 rows that did not run in the older runs

toy-leak-merge-where, orv-checks-stay, spec-old-ids-resolve and mem-start-line-held: all four PASS in run 46788446261.

### What this does and does not show

A PASS here says only that the row passed in this one run at 79c700d87; it does not say the row was repaired (a flaky row can pass once). No row was run by this goal. No cause or blame is read from this run. Of the 54, 5 are still red (FAIL) and 2 more rows are newly red; the 3 SKIPPED rows are not proven by this run; ls-narrow-triggers keeps its earlier note (fixed on main by #5970, the local rerun is recorded above).

### Red rows of run 46788446261 and their open issues

Read with `gh issue view` (state and title only) after operation-mac named the numbers; all seven are OPEN and titled "Regression: <row>". This goal drafts and files no new issue text.

| row | job | on the agreed list | issue |
|---|---|---|---|
| no-done-line-refused | regression (0) | yes | #6041 |
| scripts-no-hang | regression (10) | yes | #6043 |
| home-guard-catches-leak | regression (14) | yes | #6044 |
| cut-fails-checks | regression (2) | yes | #5975 |
| publish-tables-regen | regression (8) | yes | #5976 |
| lanes-trace-nightly | regression (2) | no (baseline unread) | #6042 |
| cut-complete | regression (10) | no (baseline unread) | #6045 |

Done line 2 is NOT met by this table: it asks for an issue that names the merged commit that broke each row, and no cause or blame is established in this file (no diff was read row by row; every real-red row is CAUSE UNKNOWN with its candidate commits). What exists is an open issue for every row red in run 46788446261; the issues were filed or kept by github-actions with the regression marker (as relayed by operation-top and operation-mac), not by this goal, and their texts were not read here. Line 2 stays open here.

### Notes after the two fresh reads of 7877d8ed2 (review pass and adversarial pass, both read-only)

- **Which sections predate which run.** The sections above this one ('The agreed red list', its 'Issues: NONE FILED by this goal' text, and the 'Existing open issue' column) were written from runs 46206233855 and 46211609760 and the issue list of that day. They are not updated: the open-issue column and 'NONE' there are superseded by the table above for the 7 rows red in run 46788446261. The retired rows release-hold-red and release-fix-pr-releases that still appear as red in the older tables were retired by a22763a69 (console C607) and are absent from run 46788446261.
- **matrix-smoke and summary (failed jobs, not rows).** matrix-smoke (Smoke set on Linux) printed `FAIL: runbook: routine health-round has no Runbook Steps line on Health` and `SMOKE ci on linux ... fail`: its own smoke check, not a regression row, and not counted in the 7 FAIL. The summary job ended with exit code 1 after it wrote the summary table (it exits non-zero when rows are red). Neither has an issue number given to this goal; whether one exists was not checked.
- **Done line 1, the local half.** The local run's `1 failed` row was not named in the earlier text (rows 52 to 54 are only likely candidates); it stays unnamed here. Done line 1 asks for GitHub's scheduled full run: the runs read are push runs, accepted for line 1 by operation-top TD2989 (11-28, confirmed by console C452, the push-run reading is C351); the acceptance itself is a decision outside this file (its terms are the ones on line 12), so on the strict wording done line 1 is accepted, not proven here, and the local half's failed row stays unnamed.
- **Done line 3.** The docs check was recorded on main at 71ee5f1bb and rerun at 50c1aca (main 8f5d73ee0). It was NOT rerun at 79c700d87 (main at run 46788446261) or at 00a06a49 (main as merged into this branch last): done line 3 is open for the current main and holds for those older mains only.
- **'28 known' against 26 rows.** The run counts 28 KNOWN rows; the agreed list holds 26 of them. The other 2 known rows are not on the agreed list and were not traced.
- **Rows 52 and 53 (ls-judge-login, ls-size-budget).** Their 'known #5343' label comes from the earlier table; a reader noted #5343 is also runbook-registry's issue (row 45). The label is unverified here; the open-issue cells (#4096, #4139) are as recorded earlier.
- **Plan file.** plan.md lines 13, 22 and 30 still say run 46204016522 is the proof and the stand-in is PENDING; they are superseded by TD2955 and TD2989 as the goal file's PR notes say.

## Done line 3: the docs check on clean main 00a06a49

Run once, on a detached worktree of main at 00a06a491 ("Merge pull request #6037 from Charlie-org146/loop/v110-release-free-tag"), from skills/workflow-docs: `python3 scripts/docs.py check`, exit 0, 5 seconds. Output, whole:

```
NOTE Confidence figures: figures not checked: could not read main's run (DOCS_FIGURES=1 reads it with gh)
NOTE: docs/wiki/Principles.md: front door kept as it is, owner o1108
SPEC 35 pages, 191 IDs, 19 pointer pages: Automation, Autonomous-sizing, Cheap-checks, Check-in-and-board, Checks-by-size, Deliver-first, Delivery, Documentation, Fast-checks, Guardrails, Health, Integrations, Machines, Monitoring, Operation, Regression, Release, Setup, Task-first
DOCS OK: 22 pages
```

Findings: none. No stale page, no refusal. The two NOTE lines are named above (figures not checked; the Principles front door kept by owner o1108). This is the main of 00a06a49, so it supersedes the older mains named in the notes above for done line 3.

## Done line 2: the commit per row, read-only (no row was run, no bisect by running)

Baseline: scheduled run 46167793301 at ab24021ef (2026-11-28T16:56Z, failure, `720 passed, 1 failed, 26 known, 12 skipped of 759`; the 1 failed row is operate-loop-under-load). Its summary table has PASS for no-done-line-refused, scripts-no-hang, home-guard-catches-leak, cut-fails-checks, publish-tables-regen and cut-complete. lanes-trace-nightly is not in that table (the row did not exist then): line 2 does not apply to it. None of the issues #5975, #5976, #6041 to #6045 names a commit in its body or comments (read with `gh issue view`).

`regression.py reads ID` printed NO TRACE for each row (a trace comes from running the row via check-reads.sh), so the files each row reads are taken from the row's command in .loop/regression.tsv and the `# reads:` line of its toy.

| row (issue) | named commit | evidence |
|---|---|---|
| no-done-line-refused (#6041) | 993f9dcb2 (merged by 63269c7f0, #6034, hourly-email-match-example) | The row runs `dev/toy/test-rows.sh DEL-10`; its DEL-10 case fails any `skills/*/scripts/*.py` that uses subprocess without `GIT_TERMINAL_PROMPT` (test-rows.sh lines 57 to 70). On main 00a06a49 exactly two scripts do: skills/workflow-monitoring/scripts/email_model.py and page_send.py. `git log --diff-filter=A` gives 993f9dcb2 for both; neither exists at ab24021ef. The issue's FAIL line names email_model.py. |
| scripts-no-hang (#6043) | 993f9dcb2 | Same DEL-10 failing line in its output (`FAIL DEL-10: ... email_model.py starts processes without the guard`). Its second output line, `no-hang: a script can prompt`, was not traced here. |
| home-guard-catches-leak (#6044) | 993f9dcb2 | Its command includes `bash dev/toy/test-rows.sh DEL-10`; the run log prints `FAIL DEL-10 ... email_model.py` for it. The other parts of its command were not shown failing. |
| publish-tables-regen (#5976) | 3c31fa075 ("Task 2 of v1.1.0: the spec is in", squash) | Passed at ab24021ef (run 46167793301). It is not in the red table of run 46200263921 at 14437c760 (this file's table above) and is red in run 46206233855 at 3c31fa075 and run 46211609760 and run 46788446261. Of the files its toy reads (wiki.py, criteria.py, docs.py, test-publish-tables.py), the only commit in ab24021ef..3c31fa075 that touches them is 3c31fa075; no commit touches them in ab24021ef..14437c760. Failing lines: `FAIL: setup: a corrupted Tests page is STALE Tests`, `FAIL: rerender names the Tests page`, `FAIL: a stale hand-written page (Automation) still refuses after rerender`. The diff of 3c31fa075 was not read line by line. |
| cut-fails-checks (#5975) | CAUSE UNKNOWN | Passed at ab24021ef; red in run 46200263921 (14437c760). Commits in ab24021ef..14437c760 that touch the files its toy reads: 70793f3c9, f7b10631a, 97cb6e2fc, 14437c760. The output the row prints is the last line only (`1 FAILED`), so the failing case is not known. Later commits that touch the same files: 04ffde5be, fe41991cd, 01fab3528. |
| cut-complete (#6045) | CAUSE UNKNOWN | Passed at ab24021ef; it is not on the agreed red list, so it was not red in runs 46206233855 and 46211609760; red in run 46788446261 only. The issue's output is a process list at a timeout: the toy ran past its limit. Commits in 8f5d73ee0..79c700d87 that touch the files its toy reads: 04ffde5be, fe41991cd, 746ee959c, 01fab3528. A timeout can also be load; not told apart here. |
| lanes-trace-nightly (#6042) | not applicable | The row is not in the baseline run's table. |

3 rows have a named commit with read evidence (993f9dcb2 for three rows, 3c31fa075 for one: 4 rows in all), 2 stay CAUSE UNKNOWN, 1 is not applicable. To name a commit for the two unknown rows, a row would have to be run at candidate commits: not done here (heavy, and cut-complete timed out in CI).

## DRAFT comments for the issues (NOT posted; a real-gh write waits for top's word)

> Old draft (shorter wording). Superseded by 'Draft comments (exact text)' and 'The comments as posted' below; those texts were posted by operation-mac.

Each is facts only: the row, the commit, the evidence line.

- **#6041, #6043, #6044** (one text each, row name changed): "Commit 993f9dcb2 (merged in #6034, hourly-email-match-example) adds skills/workflow-monitoring/scripts/email_model.py and page_send.py. Both use subprocess without GIT_TERMINAL_PROMPT, which the DEL-10 case of dev/toy/test-rows.sh refuses; this row's command runs that case. At ab24021ef the row passed (scheduled run 46167793301) and neither file existed. Source: main run 46788446261 and the DEL-10 loop at test-rows.sh lines 57 to 70."
- **#5976** (publish-tables-regen): "First red after run 46200263921 (14437c760, where it is not in the red table) and red in run 46206233855 at 3c31fa075. The one commit in that range that touches the files the toy reads is 3c31fa075 (Task 2 of v1.1.0: the spec is in). Passed at ab24021ef (run 46167793301). The diff was not read line by line, so this is the candidate by file, not a proven line."
- **#5975** (cut-fails-checks): "Passed at ab24021ef (run 46167793301); red from run 46200263921 (14437c760). Commits touching the files its toy reads before that run: 70793f3c9, f7b10631a, 97cb6e2fc, 14437c760. Cause unknown: the row prints only its last line (1 FAILED)."
- **#6045** (cut-complete): "Passed at ab24021ef (run 46167793301) and not red in runs 46206233855 and 46211609760; red in run 46788446261, where the toy ran to the timeout. Commits since 8f5d73ee0 touching its files: 04ffde5be, fe41991cd, 746ee959c, 01fab3528. Cause unknown; load not ruled out."
- **#6042** (lanes-trace-nightly): no comment: the row is not in the baseline run's table.

## Done line 2, evidence step 2: the row run on the suspect commit and its parent, and the diff lines

Allowed by top's terms (cheap, read-only; free memory 49% at the time; two isolated detached worktrees per commit, removed after). Each run is the row's own command, or the toy it calls, run once: `bash dev/toy/test-rows.sh DEL-10` and `python3 dev/toy/test-publish-tables.py`. No row that took over 5 minutes in CI was run (cut-fails-checks and cut-complete were not).

**DEL-10 rows (#6041 no-done-line-refused, #6043 scripts-no-hang, #6044 home-guard-catches-leak): 993f9dcb2.**
- Parent 1099cea9f: `bash dev/toy/test-rows.sh DEL-10` prints `PASS DEL-10`. At 993f9dcb2: it prints `FAIL DEL-10: <tree>/skills/workflow-monitoring/scripts/email_model.py starts processes without the guard`. The same line is in main's run 46788446261.
- The diff: 993f9dcb2 adds skills/workflow-monitoring/scripts/email_model.py with `import subprocess` (line 7) and `done = subprocess.run([cmd, "pr", "list", ...])` (line 103) and no `GIT_TERMINAL_PROMPT` anywhere in the file; the loop at test-rows.sh lines 66 to 68 (`grep -q "GIT_TERMINAL_PROMPT" "$s" || ! grep -q "^import subprocess\|subprocess\." "$s" || no "$s starts processes without the guard"`) refuses exactly that. page_send.py, added by the same commit, is refused the same way. Their DEL-10 reds in the older runs came from other scripts (the older red rows quote memline.py); afd3c8caf adds the guard line to five scripts (memline.py, regression_rows.py, autorelease_gate.py, promote_settings.py, console_rules.py: read from its `git show --stat`, not re-run); this is a second break.
- #6043's second output line (`no-hang: a script can prompt`) is not traced here; its first failing line is the same DEL-10 line.

**publish-tables-regen (#5976): 3c31fa075, confirmed.**
- Parent 71ee5f1bb: `python3 dev/toy/test-publish-tables.py` prints `PASS: setup: a corrupted Tests page is STALE Tests` and `PASS: rerender names the Tests page` and no FAIL. At 3c31fa075 it prints `FAIL: setup: a corrupted Tests page is STALE Tests` and `FAIL: rerender names the Tests page` (the issue's two lines).
- The diff (skills/workflow-docs/scripts/docs.py, 3c31fa075 against 71ee5f1bb): `feature_pages()` now ends `... and not guide(root, page) and page not in spec.pointers(root)]`. The toy's check is `docs.py check` printing a `STALE Tests` line, and that line comes from `render.generated(root)`, which docs.py line 203 calls only `if feature_pages(root)`. At 71ee5f1bb `docs.feature_pages(root)` returns the 19 feature pages (Automation ... Task-first); at 3c31fa075 it returns `[]`, because all 19 are pointer pages (`spec.pointers(root)` has 19). So the generated-page check is skipped and no `STALE Tests` is printed. The third FAIL in main's run (`a stale hand-written page (Automation) still refuses after rerender`) fits the same cause; it was not run separately here.

**Still CAUSE UNKNOWN: cut-fails-checks (#5975), cut-complete (#6045).** Not run (their toys are the rows that time out or print one line only; the candidate lists are in the table above). They go to operation-mac as an owner question on done line 2.

### Draft comments (exact text; NOT posted; the posting waits for top's word and goes through operation-mac)

#6041 no-done-line-refused:
```
Broken by commit 993f9dcb2 (merged by 63269c7f0, #6034, hourly-email-match-example). It adds skills/workflow-monitoring/scripts/email_model.py (and page_send.py), which use subprocess with no GIT_TERMINAL_PROMPT; the DEL-10 case this row runs (dev/toy/test-rows.sh lines 66-68) refuses that: "FAIL DEL-10: .../email_model.py starts processes without the guard". Read-only run: `bash dev/toy/test-rows.sh DEL-10` prints PASS at the parent 1099cea9f and the FAIL line at 993f9dcb2. The row passed at ab24021ef (scheduled run 46167793301). Source: main run 46788446261; goal v110-after-untested-proof evidence file.
```
#6043 scripts-no-hang:
```
Broken by commit 993f9dcb2 (merged by 63269c7f0, #6034, hourly-email-match-example). Its first failing line, "FAIL DEL-10: .../email_model.py starts processes without the guard", comes from the DEL-10 loop (dev/toy/test-rows.sh lines 66-68): email_model.py and page_send.py, both added by 993f9dcb2, use subprocess without GIT_TERMINAL_PROMPT. Read-only run: DEL-10 prints PASS at the parent 1099cea9f and FAIL at 993f9dcb2. The second line ("no-hang: a script can prompt") was not traced. The row passed at ab24021ef (scheduled run 46167793301). Source: main run 46788446261.
```
#6044 home-guard-catches-leak:
```
Broken by commit 993f9dcb2 (merged by 63269c7f0, #6034, hourly-email-match-example). This row's command includes `bash dev/toy/test-rows.sh DEL-10`, which prints "FAIL DEL-10: .../email_model.py starts processes without the guard": email_model.py and page_send.py, both added by 993f9dcb2, use subprocess without GIT_TERMINAL_PROMPT. Read-only run: DEL-10 prints PASS at the parent 1099cea9f and FAIL at 993f9dcb2. The other parts of the command were not shown failing in the run's output. The row passed at ab24021ef (scheduled run 46167793301). Source: main run 46788446261.
```
#5976 publish-tables-regen:
```
Broken by commit 3c31fa075 (Task 2 of v1.1.0: the spec is in). In skills/workflow-docs/scripts/docs.py, feature_pages() now excludes pages in spec.pointers(root); all 19 feature pages are pointer pages, so feature_pages(root) returns [] and docs.py line 203 (`render.generated(root) if feature_pages(root)`) skips the generated-page check: `docs.py check` no longer prints "STALE Tests", which this row's toy expects ("FAIL: setup: a corrupted Tests page is STALE Tests", "FAIL: rerender names the Tests page"). Read-only run: `python3 dev/toy/test-publish-tables.py` passes at the parent 71ee5f1bb and fails with those two lines at 3c31fa075. The row passed at ab24021ef (scheduled run 46167793301). Source: main run 46788446261; goal v110-after-untested-proof evidence file.
```
#5975 cut-fails-checks:
```
Cause unknown. Passed at ab24021ef (scheduled run 46167793301); red from run 46200263921 (14437c760). Commits in ab24021ef..14437c760 that touch the files its toy reads: 70793f3c9, f7b10631a, 97cb6e2fc, 14437c760. The row prints only its last line ("1 FAILED"), so the failing case is not known, and no run at a candidate commit has been made. Follow-up: dlf v110-after-untested-proof-other-1. Source: goal v110-after-untested-proof evidence file.
```
#6045 cut-complete:
```
Cause unknown. Passed at ab24021ef (scheduled run 46167793301) and not red in runs 46206233855 and 46211609760; red in run 46788446261, where the toy ran to the timeout (the issue shows the process list). Commits in 8f5d73ee0..79c700d87 that touch the files its toy reads: 04ffde5be, fe41991cd, 746ee959c, 01fab3528. A slow runner is not ruled out. One alone run on clean main 00a06a49 is pending (it runs only when swap is under 85% and free memory is at least 25%); a pass will be read as load and this issue proposed for closing, a fail will name the commit with its evidence. Source: goal v110-after-untested-proof evidence file.
```
#6042 lanes-trace-nightly: no comment (n/a: the row did not exist at ab24021ef).

### #5976 line by line (3c31fa075, read from git; the toy's read file docs.py)

The only changed lines in the toy's read files (wiki.py, criteria.py, docs.py, test-publish-tables.py) between 71ee5f1bb and 3c31fa075 are in skills/workflow-docs/scripts/docs.py (`git diff 71ee5f1bb 3c31fa075 -U0`; its other hunks add `import spec` and touch problems(), contract() and cmd_check):
- removed: `            and os.path.exists(page_file(root, page)) and not guide(root, page)]`
- added:   `            and os.path.exists(page_file(root, page)) and not guide(root, page) and page not in spec.pointers(root)]` (inside `def feature_pages(root):`)
The line they break is the call site, unchanged by 3c31fa075, docs.py line 203: `found += render.stale_blocks(root) + (render.generated(root) if feature_pages(root) else [])`. `render.generated(root)` is what returns `("STALE", "Tests", ...)` for a Tests page that differs from the fresh one (render.py lines 124 to 130). The toy's failing check is test-publish-tables.py line 47: `check("setup: a corrupted Tests page is STALE Tests", any(l.startswith("STALE Tests") for l in stale(tree)))`. With the added condition `feature_pages(root)` is `[]` at 3c31fa075 (all 19 are in `spec.pointers(root)`; at 71ee5f1bb it returns the 19 pages), so render.generated is not called and no STALE Tests line is printed. The row run on both commits (above) agrees. The `FAIL: a stale hand-written page (Automation) still refuses after rerender` in main's run was not run separately.

### DL2 stated plainly for the PR notes

DL2 is NOT fully met: causes are named with evidence for 4 rows (#6041, #6043, #6044 by 993f9dcb2; #5976 by 3c31fa075); #5975 (cut-fails-checks) is cause unknown (follow-up dlf v110-after-untested-proof-other-1) and #6045 (cut-complete) is pending its one alone run on clean main (only when swap is under 85% and free memory is at least 25%; swap was 94.5% at the last check); #6042 is not applicable. DL3 is met (docs.py check on main 00a06a49).

### The comments as posted (read with `gh issue view`, state of 2026-12-02T03:08Z)

Posted by operation-mac's gh account from the exact text of this file at c437e7d7 (not from this goal's session; #5975 with the follow-up sentence about dlf v110-after-untested-proof-other-1 added). The #6045 wording above that mentions the pending alone run is newer than what was posted: it is a local note here and is not on the issue. #6042 got no comment.

| issue | comment |
|---|---|
| #6041 | https://github.com/Charlie-org146/agent-workflow-template/issues/6041#issuecomment-7333575721 |
| #6043 | https://github.com/Charlie-org146/agent-workflow-template/issues/6043#issuecomment-7333576141 |
| #6044 | https://github.com/Charlie-org146/agent-workflow-template/issues/6044#issuecomment-7333576694 |
| #5976 | https://github.com/Charlie-org146/agent-workflow-template/issues/5976#issuecomment-7333577179 |
| #6045 | https://github.com/Charlie-org146/agent-workflow-template/issues/6045#issuecomment-7333577655 |
| #5975 | https://github.com/Charlie-org146/agent-workflow-template/issues/5975#issuecomment-7333578051 |

Terms (console C1405, ledger o1301): DL2 is not fully met. #5975 cut-fails-checks is cause unknown, with the follow-up dlf v110-after-untested-proof-other-1. #6045 cut-complete is pending its one alone run on clean main 00a06a49, run only when swap is under 85% and free memory is at least 25% (swap was 94.5% at 19:09 on 2026-12-01 PST); its result goes into a later notes commit. DL3 is met.

### What the older sections of this file say that is now superseded (after the last fresh read, at 07b1c578e)

- 'No row was run by this goal' (the Sources line and the first note): superseded by the section 'evidence step 2': four cheap read-only runs (test-rows.sh DEL-10 and test-publish-tables.py, each on a suspect commit and its parent). No heavy row was run; of the rows named in this goal, the two that the rule keeps for a question first (cut-fails-checks and cut-complete) were not run.
- The headings 'DRAFT comments ... NOT posted' and 'NOT posted' (the drafts section): superseded by 'The comments as posted': they were posted by operation-mac.
- 'Done line 2 ... no issue is drafted until operation-mac and top agree the list', 'Issues: NONE FILED by this goal' and the older #5975 count of 5 candidates (the earlier count included a commit outside the final window): superseded by the per-row table and the posted comments; the open-issue column of the older table reads 'NONE' for rows that now have issues.
- 'Done line 3 ... open' in the notes: superseded by the section 'Done line 3: the docs check on clean main 00a06a49': met.
- 'confirmed' for #5976 means: the toy passes at the parent and fails at 3c31fa075, and the changed line and the call site are quoted above. 3c31fa075 also touched problems(), contract() and cmd_check in the same file; those hunks were not ruled out as additional causes.
- Done line 1: the local run's one failed row stays unnamed and the push runs stand in for the scheduled run by operation-top's acceptance TD2989 (confirmed by console C452): stated in the notes above, repeated here so it is not lost.
