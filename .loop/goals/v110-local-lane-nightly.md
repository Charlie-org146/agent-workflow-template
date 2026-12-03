# Leave nightly rows out of the goal lane

- Slug: v110-local-lane-nightly
- Review: one
- Touches: skills/workflow-delivery/scripts/lane.py, skills/workflow-regression/scripts/regression.py, dev/toy/test-lane-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv, skills/workflow-delivery/scripts/cover_claims.py, dev/toy/test-cover.sh, dev/toy/test-cover-lane.sh, dev/toy/test-l1.py, dev/toy/test-tiers.sh, skills/workflow-regression/scripts/completion.py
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

Beyond rev5 (a build step the adversarial review forced): the lane's filter and the cover's `local` set read ONE helper, `completion.lane_left_out` / `completion.tagged` (two NEW functions in completion.py, nothing else there changes): a row is left out only if it is listed nightly AND not tagged security or private in the level record of `origin/<base>` or of HEAD, armed table or not. `completion.protected()`, `off_pr()` and the shard line (regression.py:252) are NOT changed.

The lane is stricter than the shards, on purpose: the shards use `off_pr` ("except a protected one", and only on an armed table, HEAD tags only); the lane keeps every protected row whatever the table state and whoever edited the tags. Pre-existing gaps on main for the PR shards, not fixed here (dlf v110-local-lane-nightly-break-7 and -break-8): `protected()` is empty when the table is not armed, so a protected nightly row leaves the shards, and it reads HEAD's tags only; a later goal makes `protected()` read `tagged()`, with a shard-side test. A branch that removes a base-tagged row's tag is refused by the levels gate (LEVELS_LOWERED) unless an owner record covers it.

Review notes carried: (3) a NEW row listed nightly in the same goal skips the never-seen-failing (UNPROVEN) check in the goal lane; the nightly run still fails on it (toy case). (4) `LOOP_COVER_IDS` can no longer name a nightly row, because the cover's claim never lists one; the notes' limits-edit gap (a goal adding its own nightly entry, dlf break-3) also covers retagging, which the levels gate refuses unless an owner record covers it.

In this repo today the L1 goal lane does not pick `cut-complete` (an L2 row), so no LEFT OUT line prints for it in the qa lane; the filter bites when an L0 or L1 row is listed nightly. What this goal changes for the cover: the cover's `local` set no longer carries a base-nightly row (it kept one only if protected), which is what unblocks goals such as #6050. The lane and the cover read the level records through one helper (`completion.reader`/`tagged`) and fail closed: a record that exists but can't be read keeps every nightly row in the lane (one KEPT line) and makes the cover claim nothing (LIST); a record that is not there adds no tags. `tagged()` reads the committed HEAD record, so an uncommitted tag does not protect its row in the lane.

Existing toys changed under rule 7 (console C1703): `test-cover.sh`, `test-cover-lane.sh` (one added case keeps the launch ids' order-insensitivity tested) and `test-l1.py`; every edited assertion is itemised in the console inbox (local-lane-nightly-items.md).

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
