# Template v1.2.0 goal v120-cover-skips (source #6073 Route C): the 12 skips rows and the qa/ship/pr claim are recorded from GitHub's checks, and regression_runs is read from the base.

- Slug: v120-cover-skips
- Review: one
- Touches: skills/workflow-delivery/scripts/cover.py, dev/toy/test-cover-skips.sh, .loop/regression.tsv
- ETA: 225 active minutes (estimate 180m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a diff that reaches any of the 12 skips rows, then cover.py runs none of them locally and records each from GitHub's check for the head; a row with no GitHub result is not claimed.
2. Given `regression_runs` is `actions` on the base branch and regression-pr.yml is there, then qa, ship and pr are recorded from GitHub's checks for the head; given the working copy's setting differs from the base branch's (for example `mac`), then the claim says so by name and does not silently fall back to a local lane that cannot record it.
3. The standard package line.

## Estimate

180 active minutes: the 12 skip rows 120 and the config route 60, both below.

## Verify by hand

1. Set the working copy's `regression_runs` to `mac` over a base set to `actions`, then make the qa claim. Expect: RUNS_DRIFT naming both values, no silent local run.

## PR notes

<!-- Written by the goal's own tool when the goal runs. -->

## Route C: the 12 skip rows and the config route (added by the console's scope ruling; the owner can reverse it in the brief review)

Source: #6073, "Route C (taken by the owner with the gap list)": a tool change so the cover route's 12 skips rows (cover.py:178-208, the local lane that runs them) stop running locally, so qa, ship and pr can be recorded on GitHub's checks alone. Exactly 12 names are listed there; each is a row of .loop/regression.tsv at level `land`:

| Row | What it checks (toy) |
|---|---|
| aut-email-secrets | mail settings in the schedule (test-local-schedule.sh logtrim) |
| cut-complete | a PR shard's known row passes (test-cut-complete.py) |
| ls-judge-login | local-schedule judge login (test-local-schedule.sh judge) |
| ls-log-bounded | schedule log stays bounded (logtrim) |
| ls-narrow-triggers | public repo triggers stay narrow (triggers) |
| ls-nothing-in-repo | install and status leave nothing in the repo (nothing) |
| ls-plist | the schedule plist (plist) |
| ls-private-no-workflow | private repo gets no workflow (noprivatewf) |
| ls-private-tick | private tick (privatetick) |
| ls-size-budget | scheduled size rule (scheduledrule) |
| ls-usage-steps | usage steps in the Health reference (usage) |
| package-rows-tracked | package.py walks tracked files only (test-package-tracked.py) |

How this goal covers it: cover.py stops adding these 12 rows to `local`; the claim for qa, ship and pr is recorded from GitHub's check results for those rows at the head commit, and a head with no GitHub result for a row is not claimed (never passed unseen). G1-2's merge-time record reads this claim. Tests: row `cover-skips-on-github` in the toy dev/toy/test-cover-skips.sh: with a diff reaching a skips row, `local` is empty and the claim names the row as GitHub-run (RED first against the current cover.py, which runs it locally); a head with no GitHub result for that row refuses the claim; printed lines checked require exit 0. Done line 1 covers it. Estimate +120 minutes (cover.py change 60, toy rows with red runs 40, docs 20). Removing only the config route (below) takes 60 minutes off the estimate.


### Route C, config route: `regression_runs` and regression-pr.yml (added to this goal's scope; the owner can reverse it)

The slip, in plain words: the qa step of two goals could not be recorded because the repo's settings pointed the regression runs at the local Mac lane instead of GitHub Actions, so no claim from GitHub's checks could be made and the step stalled with no clear reason.

What the code does today (read, not run): .loop/config.json sets `regression_runs` ("actions" at origin/main now; "mac" is for a private repo). cover.py facts() (line 101) returns code `RUNS` when the setting is not "actions", and lane() then calls `off()` and runs the whole lane locally, never recording the GitHub claim. The same function reads regression-pr.yml from origin/main (`WF` when it is missing or not pinned) and refuses on a private repo (`PRIV`). The workflow regression-pr.yml runs L1 rows in 8 shards plus a tree shard on every pull request; it is the GitHub check the claim should read. Other readers of the setting (defects.py, enforce.py, workflows.py, seed.py, lanes_cli.py) are unchanged.

What this goal changes:
1. cover.py reads `regression_runs` from origin/<base> (the same place it reads regression-pr.yml), not from the working copy; when the working copy's value differs, the claim line names both values and the fix (`RUNS_DRIFT`), instead of a silent local run.
2. With "actions" on the base and the workflow present, qa, ship and pr are recorded from the GitHub check runs of regression-pr.yml for the head (the same GitHub-record path as done line 1), so a head with no GitHub result is not claimed.
3. With "mac" (a private repo) nothing changes: the local lane runs and its claim is recorded as before.

Tests (seen RED first, GitHub only): row `cover-runs-from-base` in the toy dev/toy/test-cover-skips.sh: a working copy set to `mac` over a base set to `actions` today prints the `RUNS` fallback and no GitHub claim (RED); after the change it prints `RUNS_DRIFT` naming both values (GREEN); a base of `actions` with the workflow present and a head with passing checks records the claim from GitHub. Printed lines checked require exit 0 (goal G5's rule; this goal reads its result). Done line 2 covers it. Estimate +60 minutes (cover.py 30, toy rows with red runs 20, docs 10).
