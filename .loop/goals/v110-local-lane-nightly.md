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

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
