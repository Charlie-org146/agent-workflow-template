# Open findings and open v1.1.0 issues, 2026-12-01

Read on 2026-12-01 for task 29 (goal findings-count). A finding is open when its goal record's decisions file holds it with no close entry, read through the tool's own finding reader (`outcomes.findings`). The class is the finding's first class (a finding may carry more). Each one-line text is the finding's text with spaces collapsed and cut at 140 characters; the full text stays in the goal record. Session names in the text (the operation sessions) are written as "the operation session". Rows tripping the private-name, address or path checks are replaced by a plain phrase and counted below. One task id inside one row's text was replaced by the plain phrase "the operation session"; no row was withheld.

| Where | Open |
|---|---|
| Mac goal records | 31 |
| PC goal records | 2 |
| Open issues on milestone v1.1.0 | 34 |
| Rows withheld by the checks | 0 |

## Mac goal records

| Goal | No. | Class | One line |
|---|---|---|---|
| v110-after-untested-proof | 3 | a change to what a feature promises | design choice at plan: done line 1 says "GitHub's scheduled full run", and the queued run 46204016522 is a full dry run at 71ee5f1bb. Owner … |
| v110-after-untested-proof | 5 | a change to what a feature promises | design choice at plan: done line 2 gives an issue only to a row that is red after the merges AND has evidence it passed on ab24021ef; a red … |
| v110-after-untested-proof | 7 | a change to what a feature promises | design choice at plan: done line 2 stays open until the issues are filed, and the filing is a real-gh write that waits for the operation … |
| v110-codex-toy-flow | 8 | a test loosened or deleted | the branch changes dev/toy/test-codex.sh |
| v110-codex-toy-flow | 10 | a test loosened or deleted | the branch changes dev/toy/test-local-schedule.sh |
| v110-console-package | 4 | a test loosened or deleted | the branch changes dev/toy/test-console.py |
| v110-console-records | 5 | a change to what a feature promises | design choice at plan: (a plain choice) done line 5's evidence: keep the plan's weaker evidence writer (a named session writes reader and … |
| v110-console-rules | 4 | a change to what a feature promises | design choice at plan: scope of "every step" (done line 1): worker.py launch, watch.py mend, autorelease.py, release.py, review.py, … |
| v110-production-gate | 7 | a change to what a feature promises | design choice at plan: done line 5 (the loop reads its settings: the template's own loop runs main, adopting repos run production) is half … |
| v110-production-gate | 10 | a change to what a feature promises | design choice at plan: done lines 1 and 9 cannot be enforced by a ruleset per workflow (GitHub rulesets name bypass actors, not workflows): … |
| v110-production-gate | 12 | a change to what a feature promises | design choice at plan: done line 8: the skips RESULT is attested by whoever dispatches the promotion (the owner or the watcher); nothing … |
| v110-production-gate | 14 | steward merges | design choice at plan: done line 2 makes size-limit and docs failures refuse a merge: main fails dev/package.py --static and has stale … |
| v110-production-gate | 16 | a change to what a feature promises | design choice at plan: done lines 1, 4, 8 and 9 as the red team found them: line 1 and 9 are detective (the settings plus a health check), … |
| v110-quick-github-tests | 4 | a change to what a feature promises | design choice at plan: done line 2 ("a green full GitHub run on the exact head, with no budget and every row named, refusing on CI_PENDING, … |
| v110-quick-github-tests | 7 | a change to what a feature promises | design choice at plan: done line 2 says "a green full GitHub run on the exact head, with no budget and every row named". The pull request's … |
| v110-quick-github-tests | 13 | security and sandbox settings | design choice at plan: the shard command in lanes_cli.py (and the regenerated regression-pr.yml) now changes several lines, not only the … |
| v110-quick-github-tests | 16 | a change to what a feature promises | design choice at plan: done line 1 asks for a local run of the skips rows with its RESULT kept in the run record, but the merge gate … |
| v110-spec-in-2 | 2 | a change to what a feature promises | design choice at plan: Is a how-to-use guide an "old page"? the operation session says no; the owner may overrule (the plan keeps … |
| v110-spec-in-2 | 7 | a change to what a feature promises | design choice at review: the Deployments gap (old DOC-14 has no spec page; FEAT-1 'Where it runs' keeps none of its 10 promises): the owner … |
| v110-spec-in-2 | 9 | a change to what a feature promises | design choice at review: reg2-wording (requirement text on no spec page, task-end item 21) and home-stale-clears (#5949) are branch-added … |
| v110-spec-in-2 | 11 | a change to what a feature promises | design choice at review: skills/loop-files.md:275,311 and its codes table still state the old release promise (outside Touches, checked by … |
| v110-spec-in-2 | 14 | a change to what a feature promises | design choice at review: the Deployments gap (old DOC-14 has no spec page; FEAT-1 'Where it runs' keeps none of its 10 promises): the owner … |
| v110-spec-in-2 | 16 | a change to what a feature promises | design choice at review: reg2-wording (requirement text on no spec page, task-end item 21) and home-stale-clears (#5949) are branch-added … |
| v110-spec-in-2 | 18 | a change to what a feature promises | design choice at review: skills/loop-files.md:275,311 and its codes table still state the old release promise (outside Touches, checked by … |
| v110-spec-in-2 | 22 | a change to what a feature promises | design choice at qa: the Deployments gap (old DOC-14 has no spec page; FEAT-1 'Where it runs' keeps none of its 10 promises): the owner … |
| v110-spec-in-2 | 24 | a change to what a feature promises | design choice at qa: reg2-wording (requirement text on no spec page, task-end item 21) is a known entry that masks a red this branch caused … |
| v110-spec-in-2 | 26 | a change to what a feature promises | design choice at qa: red team, done line 6: skills/workflow-release/scripts/review.py:293 promote checks the tag only as a local ref and … |
| v110-spec-in-2 | 31 | a change to what a feature promises | design choice at qa: skills/loop-files.md:275,311 and its codes table still state the old release promise; release.py cut --bump patch is … |
| v110-spec-in-2 | 33 | a test loosened or deleted | design choice at qa: plan-review changes (not done): delete or replace test-runbook.sh's vacuous '## After' case; a follow-up to let the … |
| v110-spec-in-2 | 35 | a change to what a feature promises | design choice at review: skills/loop-files.md:275,311 and its codes table still state the old release promise (outside Touches, checked by … |
| v110-spec-in-2 | 37 | a change to what a feature promises | design choice at review: red-team findings routed deliver-first (not fixed): test-release-off.py local-only tag check, test-spec rows and … |

Seven of the 31 repeat an earlier row's text at a later stage of the same goal (the same question recorded at plan, review and qa); each is a separate open entry in its goal record.

## PC goal records

Came by message from the PC's operation session on 2026-12-01 (it read its goal records the same way), the text cut by the same rule as the Mac rows. The PC's two open findings are on the owner's morning list with no record, and their goal merged as #6004.

| Goal | No. | Class | One line |
|---|---|---|---|
| v110-system-map-2 | 4 | a change to what a feature promises | design choice at plan: Done line 2 with two pictures: both show every feature, so each page sits in two boxes. This plan reads "in no box… |
| v110-system-map-2 | 8 | a change to what a feature promises | design choice at plan: Done line 3's marks reach a spec box only through its page file or a `path` row (docs.tsv has no spec rows).… |

## Open issues on milestone v1.1.0

The class is the issue's labels.

| Issue | Class | One line |
|---|---|---|
| #5860 | none | Deferred red-team breaks: v110-fast-steps-2 (Task 1 deliver-first) |
| #5861 | none | Deferred red-team breaks: v110-fast-reads-decl (Task 1 deliver-first) |
| #5862 | none | Deferred red-team breaks: gate-refuses-stubs (Task 1 deliver-first) |
| #5863 | none | Deferred red-team breaks: retired-stays-retired (Task 1 deliver-first) |
| #5864 | none | Deferred red-team breaks: later-steps-plan-gate (Task 1 deliver-first) |
| #5865 | none | Deferred red-team breaks: v110-fast-checks (Task 1 deliver-first) |
| #5866 | none | Deferred red-team breaks: v110-fast-ci-2 (Task 1 deliver-first) |
| #5867 | none | tables-prep-151 row limit raised for v110-fast-cut (deferred) |
| #5868 | none | lanes-trace kept out of PR shards for v110-fast-cut (deferred) |
| #5869 | none | Deferred red-team breaks: pr-rows-under-limit (Task 1 deliver-first) |
| #5873 | none | Seven rows fail only in local lanes that use the real HOME and live loop state |
| #5874 | none | Deferred red-team breaks: lane-home-isolation (Task 1 deliver-first) |
| #5875 | none | Deferred red-team breaks: main-green-after-fast-cut (Task 1 deliver-first) |
| #5876 | none | Plan step for goal wiki-commit-front-files ran through the review skills one by one, not through autoplan |
| #5877 | none | Deferred red-team breaks: wiki-commit-front-files (Task 1 deliver-first) |
| #5878 | none | Releases from v1.0.113 onward have no release note (main) |
| #5879 | none | Stored confidence figures do not refresh until a later fix (HLT-2, DOC-25) |
| #5881 | none | Deferred red-team breaks: v110-tsk12-14-text (Tasks 12-14 deliver-first) |
| #5882 | none | CI time variance: tables-prep-151 and red-race-135 cut on #5880's first run |
| #5883 | none | Release step picks an existing tag: VERSION says 1.0.112, tags run to v1.0.168 |
| #5884 | none | docs.py audit rewrites generated figures of rows the goal did not touch |
| #5885 | none | DLF-1 follow-up: bound continuation by how hard a step is to reverse |
| #5886 | none | Deferred red-team breaks: v110-cbs-asz (Tasks 12-14 deliver-first) |
| #5887 | none | Deferred red-team breaks: v110-dlf-1 (Tasks 12-14 deliver-first) |
| #5890 | none | v110-tsk-1: accepted red-team breaks (settle at the v1.1.0 cut) |
| #5892 | none | v110-cbs-asz: review follow-ups and one stated limit (settle at the v1.1.0 cut) |
| #5893 | none | v110-dlf-1: review follow-ups and one security note (settle at the v1.1.0 cut) |
| #5895 | main-red | codex-key-commands fails on main in a clean environment (cause not yet known) |
| #5897 | none | v110-make-room part A: follow-up lines from the plan review |
| #5898 | defect | goal.py record auto-approves a PENDING line that names an owner question |
| #5899 | none | Task first (v110-tsk-1): review findings left for a later goal (other class; safety and privacy ones were fixed) |
| #5900 | regression | pr-commit-scope runs at about 200 s on main (its row limit) |
| #5901 | none | v110-make-room part A: follow-up lines from the review |
| #5903 | regression | Re-running a single regression shard makes rows fall between partitions |
