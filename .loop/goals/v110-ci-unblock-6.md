# Unblock main's CI: two known-red rows named, cut-complete nightly, task-first split, promote descriptions fixed, merge.py's stale-wiki step quieted, and the lanes-trace toy checking only lanes-trace rows

- Slug: v110-ci-unblock-6
- Review: one
- Touches: .loop/regression.tsv, .loop/regression-known.tsv, .loop/regression-limits.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv, docs/wiki/Tests.md, docs/inventory/Rules-inventory.md, skills/workflow-release/scripts/merge.py, dev/toy/test-lanes-trace-nightly.py, dev/toy/test-merge-stale-wiki.py, skills/workflow-release/scripts/wiki.py, skills/workflow-release/scripts/release.py, skills/workflow-docs/scripts/audit.py, docs/wiki/Documentation.md, .loop/kept/v110-ci-unblock-6.tsv
- ETA: 680 active minutes (estimate 541m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. regression-known.tsv names cut-fails-checks and publish-tables-regen (both finish red) as known-red, each with its exact reason citing main run 46798406592 (jobs 143180379443, 143180379166) and what it guards (DEL-26; AUT-5), and a follow-up dlf line each.
2. cut-complete moves to the nightly level (regression-limits.tsv "nightly", reason: it runs a whole nightly lane and timed out at 900 s even on main; job 143180379258), so it still runs nightly and leaves the PR shards; a dlf follow-up to speed it up.
3. The chained task-first row is replaced by one row per fast toy it runs (test-task-first.py, test-task-first-2.py, test-task-first-3.py), each requiring that toy's ALL PASS; the id task-first is kept for the first toy (no row removed), the others take ids not clashing with task-first-1..5, risk:private kept; task-first-4 is unchanged.
4. The 4 promote-* row descriptions (promote-red, promote-skips, promote-not-main, promote-sha-mismatch) are rewritten into Given/when/then via regression.py, each with a changed: approval line.
5. merge.py's stale-wiki step uses the SAME quieted check as docs.py check (a one-line fix), with a toy that is red on main and green after.
6. test-lanes-trace-nightly.py checks only the lanes-trace rows (their exact text and level), not whole-file equality, and one case still goes RED, with its own FAIL line, when a lanes-trace line changes.
7. The docs and test checks pass, merge.py's stale-wiki check passes on the head, new rows' seen_red dates come only from red runs showing their own FAIL lines, and existing tests and rows stay as they are apart from lines 1–6.

## Verify by hand

1. Run `python3 dev/toy/test-merge-stale-wiki.py`.
   Expect: it prints ALL PASS (8 PASS lines), among them that wiki.pending() itself reports no routines.tsv line while release.docs_trouble still reports the two.
2. Run `python3 dev/toy/test-lanes-trace-nightly.py`.
   Expect: it prints ALL PASS, and it fails with `FAIL: rows/lanes-trace line changed in ...` when a lanes-trace line is edited.
3. Run `grep -c . .loop/regression-known.tsv` and look for cut-fails-checks and publish-tables-regen; look for the cut-complete line in .loop/regression-limits.tsv.
   Expect: both known-red lines name main run 46798406592 and a dlf follow-up; the cut-complete line says nightly.
4. Run `python3 skills/workflow-docs/scripts/docs.py check`.
   Expect: it prints DOCS OK.

## PR notes

- The quiet applies at the merge step and wiki.py prepare (which merge runs first); the cut gate and reviewer are unchanged.
- Known-red and nightly (C1644, C1631, C1634): cut-fails-checks and publish-tables-regen are known-red on main run 46798406592 (jobs 143180379443, 143180379166); both end by assertion, not by time-out; while the lines stand a break in the DEL-26 and AUT-5 gates passes CI silently, and no PR row exercises the cut gate (dlf v110-ci-unblock-4-other-1). cut-complete timed out at 900 s on job 143180379258 and runs nightly only (relevel L2). The failing case of cut-fails-checks is not named in the CI log tail: dlf -other-1 and -other-4 follow it up; dlf -other-2, -other-3 cover publish-tables-regen and the cut-complete speed-up. The nightly lane check is local to a log read: nobody ran main's CI job beyond reading it.
- task-first-4 has its own 600 s limit (owner record o1325; about 3m39s locally, over 300 s on PR runners); the row itself is unchanged. task-first keeps its id for test-task-first.py; task-first-toy-2 and -3 run the other two fast toys; every toy file and assertion is unchanged.
- Red proofs: each new or changed row's seen_red date (task-first, task-first-toy-2, task-first-toy-3, merge-stale-wiki-quiet) was written by regression.py red with a break that exits 0 only when the toy printed its own FAIL line; the new merge toy and the lanes-trace red case were also run by hand: on main (a separate clone at 00a06a491) the merge toy prints 4 FAIL lines and "4 FAILED"; editing a lanes-trace line prints "FAIL: rows/lanes-trace line changed in ...".
- The quiet in wiki.pending() runs the head tree's own spec.py by path (the same trust as the tree's docs.py already run there) and fails closed; dlf v110-ci-unblock-6-other-5 asks for a gate-from-main follow-up.
