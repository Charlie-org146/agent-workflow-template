# Task 16 (owner o1186), goal 0, Main's PR checks pass again: this comes first, because task 20's untested merge left every pull request red, and task 16's own pull requests would fail too.

- Slug: v110-main-checks-green
- Review: one
- Touches: .loop/regression-limits.tsv, skills/workflow-delivery/scripts, skills/workflow-regression/scripts, skills/workflow-release/scripts, listing.json, docs/wiki, .loop/goals
- ETA: 490 active minutes (estimate 391m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. lanes-trace's own limit in .loop/regression-limits.tsv is set to its measured time plus 25% (one timing run first), so a PR shard no longer leaves it LEFT (C293).
2. `dev/package.py --static` passes on main: sizing.py, regression.py and autorelease.py each under the 20 KB script limit with no behaviour change, and `regression.py ids` named in the command listing.
3. Main's docs check shows no STALE page.
4. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
