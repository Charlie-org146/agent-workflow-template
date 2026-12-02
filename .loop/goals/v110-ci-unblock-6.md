# Unblock main's CI: two known-red rows named, cut-complete nightly, task-first split, promote descriptions fixed, merge.py's stale-wiki step quieted, and the lanes-trace toy checking only lanes-trace rows

- Slug: v110-ci-unblock-6
- Review: one
- Touches: .loop/regression.tsv, .loop/regression-known.tsv, .loop/regression-limits.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv, docs/wiki/Tests.md, docs/inventory/Rules-inventory.md, skills/workflow-release/scripts/merge.py, dev/toy/test-lanes-trace-nightly.py, dev/toy/test-merge-stale-wiki.py, skills/workflow-release/scripts/wiki.py, skills/workflow-release/scripts/release.py, skills/workflow-docs/scripts/audit.py, docs/wiki/Documentation.md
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
