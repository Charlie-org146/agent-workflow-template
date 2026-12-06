# Template v1.2.0 goal v120-cover-skips (source #6073 Route C): the 12 skips rows and the qa/ship/pr claim are recorded from GitHub's checks, and regression_runs is read from the base.

- Slug: v120-cover-skips
- Review: one
- Touches: skills/workflow-delivery/scripts/cover.py, dev/toy/test-cover-skips.sh, .loop/regression.tsv
- ETA: 265 active minutes (estimate 209m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a diff that reaches any of the 12 skips rows, then cover.py runs none of them locally and records each from GitHub's check for the head; a row with no GitHub result is not claimed.
2. Given `regression_runs` is `actions` on the base branch and regression-pr.yml is there, then qa, ship and pr are recorded from GitHub's checks for the head; given the working copy's setting differs from the base branch's (for example `mac`), then the claim says so by name and does not silently fall back to a local lane that cannot record it.
3. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
