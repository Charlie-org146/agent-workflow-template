# Leave nightly rows out of the goal lane

- Slug: v110-local-lane-nightly
- Review: one
- Touches: skills/workflow-delivery/scripts/lane.py, skills/workflow-regression/scripts/regression.py, dev/toy/test-lane-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv, skills/workflow-delivery/scripts/cover_claims.py, dev/toy/test-cover.sh, dev/toy/test-cover-lane.sh, dev/toy/test-l1.py, dev/toy/test-tiers.sh
- ETA: 325 active minutes (estimate 260m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. The goal lane (lane.py and tiers) leaves out rows whose regression-limits.tsv entry is "nightly", exactly as the PR shards do, and says which it left out and why. Their nightly runs are unchanged.
2. A toy shows a nightly-entry row left out of a goal lane, red on main with its own FAIL line (a separate clone, TD3580; a minimal env, TD3581) and green after. Its rule-7 diff goes to the console inbox.
3. The docs and test checks pass, and existing tests and rows stay as they are apart from rule-7-approved changes.

## PR notes

What this changes: the goal lane (`regression.py run land --reuse --tier goal`, the command lane.py's `lane_argv` builds) leaves out the rows `regression-limits.tsv` lists nightly, as the pull request shards already do, and prints one `LEFT OUT n nightly rows (regression-limits.tsv; they still run in the nightly run): ids` line. Protected (security or private) rows stay in, as `completion.off_pr` already says; an explicit `--ids` list keeps naming every row it asks for; the nightly run, a typed level run and the release step's lane (`run <ci_levels|nightly> --reuse --tier goal`) are unchanged.

The fix site is `regression.py cmd_run`'s tier path (the filter on `picked`, before `tiers.plan`), not lane.py: lane.py is in the goal's Touches and is deliberately not edited.

`cover_claims.py select()` goes beyond line 1's letter ("lane.py and tiers"): the lane no longer runs the base's nightly rows, so the cover no longer claims or plans them locally (`local` keeps the skips rows and the protected nightly rows; `covered` still excludes every nightly row), and its lane planner filters the same set. A changed nightly row is therefore proved by the nightly run, not before merge; the cover prints no per-row line for it. The goal lane at L2 (a goal tier that maps to L2) is filtered too, because the filter follows the `land` word.

Known gap (recorded, not fixed here; dlf v110-local-lane-nightly-break-3): a goal can add its own nightly entry to `regression-limits.tsv` and take a row out of the PR shards and, after this goal, its local lane; no code checks the `nightly:<id>` approval line in `dev/toy/approved-row-changes.tsv` (it is human review at the rule-7 console only). This exists today for the PR shards; this goal extends it to the local lane; a later goal (not this one) makes both honour a nightly entry only with its approval line. Also: a row the base lists nightly but the head un-lists runs nowhere before merge (the PR job on the merge ref runs it afterwards).

Existing toys changed under rule 7 (console C1703): `test-cover.sh`, `test-cover-lane.sh` (one added case keeps the launch ids' order-insensitivity tested) and `test-l1.py`; every edited assertion is itemised in the console inbox (local-lane-nightly-items.md).

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
