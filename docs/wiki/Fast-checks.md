<!-- workflow-docs -->
# Fast checks

Review: **Unreviewed**

How to use: [How-to-use-Fast-checks](How-to-use-Fast-checks)

## Problem

- Status: written, not built. Built by goal v110-skp-1. Reviewed approves the wording; availability is shown separately.
- My fast-cut ran 3 local test runs and 2 wiki regenerations before its PR, and the PR's full GitHub run then covered every test anyway.
- Checks have no time limit, so one slow check holds every later step.

## Requirements

### Functional

- SKP-1: **Reviewed 2026-11-24** Fast checks: skip what a later check covers, and time-limit the rest <!-- reviewed d78eaff4 -->
  - Principle 3 (Fast). Page: docs/wiki/Fast-checks.md.
  - ### Problem
  - My fast-cut ran 3 local test runs and 2 wiki regenerations before its PR, and the PR's full GitHub run then covered every test anyway.
  - Checks have no time limit, so one slow check holds every later step.
  - ### Requirements
  - SKP-1.1 Each check names the later check that covers the same risk. When that later check is certain to run on the same change, the earlier one is skipped, and the record names the cover. One example: the local test run, when the PR's reached-test run on GitHub is the merge evidence.
  - **Metric.** Checks run whose risk a later check on the same change fully covers. Target 0.
  - **Test.** A goal whose PR gets a reached-test run on GitHub records no local test run, and names that run as the cover.
  - SKP-1.2 Generated files are regenerated once, from committed data only, right before the leak read. They're never regenerated in a loop.
  - **Metric.** Regenerations per goal past one. Target 0.
  - **Test.** A goal that changes a test row regenerates the wiki once, and the leak read covers that commit.
  - SKP-1.3 Each check has a time limit at each level: a goal step, a PR, a merge and a release. A check over its limit shows "missed: <cause>", and the next step starts at once.
  - **Metric.** Checks over their limit with no cause shown. Target 0.
  - **Test.** A check past its 5-minute limit shows its cause, and the goal's next step has already started.
  - ### Non-goals
  - It never skips a check on CBS-1.2's fixed list.
  - It doesn't choose which checks a size runs: that's CBS-1.
  - ### Reference
  - adapted: Google's presubmit practice (light checks early; the full suite still runs before submit).
  - adapted: Lean "remove waste before optimising".
  - own: the covered-by skip, recorded with its cover.

- QUICK-3: **Unreviewed** No full test lane runs on the machine
  - No full test lane runs on the machine. Tests run on GitHub (Pull request tests). A machine runs a lane only when GitHub is unavailable.
  - Status: written, not built. Built by goal v110-quick-github-tests.
  - It extends SKP-1.1 for the test step: the local test run is skipped whenever GitHub is available, not only when a reached-test run covers it.
- QUICK-5: **Unreviewed** A machine runs only the tests GitHub can't run
  - A machine runs only the tests GitHub can't run: the rows in the skips list that the change reaches, before the pull request. Every other test is proven by the pull request's full run on GitHub, on the exact head, before the merge.
  - Status: written, not built. Built by goal v110-quick-github-tests.
  - **Metric.** Rows run on the machine that GitHub can run, while GitHub is available. Target 0.
  - **Test.** Given a change that reaches one GitHub-runnable row and one skips-list row, when the goal's test step runs, then only the skips-list row runs on the machine, and the merge waits for the full GitHub run on the exact head.
  - **Test.** Given GitHub is unavailable, when the test step runs, then the old local lane runs and the record says why.

### Non-functional

None

## Non-goals

- It never skips a check on CBS-1.2's fixed list.
- It doesn't choose which checks a size runs: that's CBS-1. <!-- still true at v110-main-red: the regression job's full-history checkout changes nothing here -->

## Success metrics

- **Metric.** Checks run whose risk a later check on the same change fully covers. Target 0.
- **Metric.** Regenerations per goal past one. Target 0.
- **Metric.** Checks over their limit with no cause shown. Target 0.

## Revisions

### SKP-1

| rev | date | text | why | approved |
|---|---|---|---|---|
| r1 | 2026-11-24 | Fast checks: skip what a later check covers, and time-limit the rest <br> Principle 3 (Fast). Page: docs/wiki/Fast-checks.md. <br> ### Problem <br> My fast-cut ran 3 local test runs and 2 wiki regenerations before its PR, and the PR's full GitHub run then covered every test anyway. <br> Checks have no time limit, so one slow check holds every later step. <br> ### Requirements <br> SKP-1.1 Each check names the later check that covers the same risk. When that later check is certain to run on the same change, the earlier one is skipped, and the record names the cover. One example: the local test run, when the PR's reached-test run on GitHub is the merge evidence. <br> **Metric.** Checks run whose risk a later check on the same change fully covers. Target 0. <br> **Test.** A goal whose PR gets a reached-test run on GitHub records no local test run, and names that run as the cover. <br> SKP-1.2 Generated files are regenerated once, from committed data only, right before the leak read. They're never regenerated in a loop. <br> **Metric.** Regenerations per goal past one. Target 0. <br> **Test.** A goal that changes a test row regenerates the wiki once, and the leak read covers that commit. <br> SKP-1.3 Each check has a time limit at each level: a goal step, a PR, a merge and a release. A check over its limit shows "missed: <cause>", and the next step starts at once. <br> **Metric.** Checks over their limit with no cause shown. Target 0. <br> **Test.** A check past its 5-minute limit shows its cause, and the goal's next step has already started. <br> ### Non-goals <br> It never skips a check on CBS-1.2's fixed list. <br> It doesn't choose which checks a size runs: that's CBS-1. <br> ### Reference <br> adapted: Google's presubmit practice (light checks early; the full suite still runs before submit). <br> adapted: Lean "remove waste before optimising". <br> own: the covered-by skip, recorded with its cover. | migration r1; date from its stamp | o916: "Approve all three (Recommended)" |

### QUICK-3

| rev | date | text | why | approved |
|---|---|---|---|---|
| r1 | 2026-11-28 | No full test lane runs on the machine <br> No full test lane runs on the machine. Tests run on GitHub (Pull request tests). A machine runs a lane only when GitHub is unavailable. <br> Status: written, not built. Built by goal v110-quick-github-tests. <br> It extends SKP-1.1 for the test step: the local test run is skipped whenever GitHub is available, not only when a reached-test run covers it. | QUICK-3 as approved on 11-24, never built by task 1 (D76); it extends SKP-1.1 for the test step; the record's route word is `route:`, the size-table form is `github` | o1171: the owner's approved wording (o1174) |

### QUICK-5

| rev | date | text | why | approved |
|---|---|---|---|---|
| r1 | 2026-11-28 | A machine runs only the tests GitHub can't run <br> A machine runs only the tests GitHub can't run: the rows in the skips list that the change reaches, before the pull request. Every other test is proven by the pull request's full run on GitHub, on the exact head, before the merge. <br> Status: written, not built. Built by goal v110-quick-github-tests. <br> **Metric.** Rows run on the machine that GitHub can run, while GitHub is available. Target 0. <br> **Test.** Given a change that reaches one GitHub-runnable row and one skips-list row, when the goal's test step runs, then only the skips-list row runs on the machine, and the merge waits for the full GitHub run on the exact head. <br> **Test.** Given GitHub is unavailable, when the test step runs, then the old local lane runs and the record says why. | The owner's rule of 11-28 (C258): only keep what cannot run on GitHub as a local run; every other row runs on the pull request | o1175: task 20 approved as written (o1180, "83 all") |

## Tests

| Test | Kind | Guards | Checks | Last result |
|---|---|---|---|---|
| [cover-claim](Tests#t-cover-claim) | requirement | SKP-1 | Given a goal whose PR will get L1 on GitHub, when its qa lane starts, then the covered rows run no local row, only the uncovered rows run as a partial lane, every unknown keeps the whole lane, and the cover is never granted at pr. | PASS 2026-11-27 |
| [cover-ids-lane](Tests#t-cover-ids-lane) | requirement | SKP-1 | Given a lane that runs only some rows, when regression.py run takes --ids, then exactly those rows run as one lane with the memory wait and a slot, no tracked file is written and the record keeps the other rows. | PASS 2026-11-27 |
| [cover-moves](Tests#t-cover-moves) | requirement | SKP-1 | Given the reach finder moved to row_reach.py, when the modules load, then the moved code is byte for byte the old code, every old name still resolves, every entry point imports alone and in the cycle orders, and the runner fingerprint covers the new files. | PASS 2026-11-27 |
| [cover-batch-body](Tests#t-cover-batch-body) | requirement | SKP-1 | Given a goal that ran with a cover, when a batch merge names it, then the batch is refused with COVER_NOBATCH, and a failed PR body edit refuses with BODY_STALE without a merge, lane or push. | PASS 2026-11-27 |
| [cover-lane](Tests#t-cover-lane) | requirement | SKP-1 | Given a goal that runs with a cover, when its lane is narrowed, recorded, reused, cut or planned again, then a narrowed pass counts only while the claim lists exactly its rows, cut, failed and unproven rows stay local, the whole base workflow is pinned, and a late loss's bookkeeping commit changes no tested input. | PASS 2026-11-27 |
| [github-down-runs-lane](Tests#t-github-down-runs-lane) | requirement | QUICK-3 | Given GitHub is unavailable (gh fails, the origin is not GitHub, or Actions is not the run source), when the test step runs, then the local lane runs as today and the record names the local route and why. | not run |
| [github-size-form](Tests#t-github-size-form) | requirement | QUICK-3 | Given the size table, when it is read, then full-test-run has the form github in every size (the same pass count as full, no other fixed check may take it), and a CHECK line that says full while the goal is on the github route is refused. | not run |
| - | requirement | QUICK-3 | no passing test | not enforced |
| [github-record-no-lane](Tests#t-github-record-no-lane) | requirement | QUICK-5 | Given a goal's test or ship step with GitHub available, when its local run is planned, then the local set is exactly the skips rows the change reaches (all of them when unmapped), every other row is covered by the pull request's run, a failed reach call keeps the full lane, and a dropped claim leaves its RESULT and the local route on the record. | not run |
| [github-merge-needs-green](Tests#t-github-merge-needs-green) | requirement | QUICK-5 | Given a goal's pull request, when it is merged, then it needs a green run of every required check on the exact head, and CI_PENDING, CI_RED, CI_MISSING, CI_SKIPPED (a SKIPPED or NEUTRAL shard or affected check) and CI_LOCAL_MISSING (a red or missing local run of the skips rows) refuse, while the merge-queue job small, skipped on a pull request, stays green. | not run |
| [github-ids-nightly](Tests#t-github-ids-nightly) | requirement | QUICK-5 | Given a sharded pull request run, when regression.py run takes --ids, then the nightly rows it names run too (each row in exactly one shard), without --ids they are still dropped, and the run waits for no slot or memory on a runner. | not run |
| [promote-ok](Tests#t-promote-ok) | requirement | QUICK-5 | Given a main commit with a green full GitHub run, a green quick-checks run and a green local run of the skips rows, when a promotion runs, then the gate passes and the record keeps the commit, the run and the skips RESULT line. | not run |
| [promote-red](Tests#t-promote-red) | requirement | QUICK-5 | Given the full run of the commit is red, pending or missing (or the quick-checks run is missing), then the promotion refuses with PROMOTE_RED, PROMOTE_PENDING or PROMOTE_MISSING, and an in-progress rerun is pending, never the older green run. (not yet Given/When/Then) | not run |
| [promote-skips](Tests#t-promote-skips) | requirement | QUICK-5 | Given the skips run is red or missing, then the promotion refuses with PROMOTE_SKIPS_RED or PROMOTE_SKIPS_MISSING and names the command. (not yet Given/When/Then) | not run |
| [promote-not-main](Tests#t-promote-not-main) | requirement | QUICK-5 | Given a commit that is not on main, a cherry-pick, or a direct commit on production, then the promotion refuses with PROMOTE_NOT_MAIN. (not yet Given/When/Then) | not run |
| [promote-sha-mismatch](Tests#t-promote-sha-mismatch) | requirement | QUICK-5 | Given a run for one commit and a promotion of another, or a skips RESULT for another commit, then the promotion refuses with PROMOTE_SHA_MISMATCH. (not yet Given/When/Then) | not run |
| - | requirement | QUICK-5 | no passing test | not enforced |
