# Plan notes: v120-cover-skips

## ETA record

goal.py new wrote `- ETA: 265 active minutes (estimate 209m plus a 25% margin)`. Cause: fit_budget.eta_line(fields) prints the figure the monitor's eta_new computed at freeze from the three done lines and three touched files; it does not know the scope the approved text carries. The approved text sets 225 active minutes, and the commit after the freeze made the goal file byte-identical to it. If a later step rewrites the ETA, the build stops and reports.

## Checked against the code

cover.py exists: facts() (line 101 returns `RUNS` when `regression_runs` is not `actions`), lane() (line 178-208, builds `claim` and `local`, calls off() and the local lane), select() (delegates to cover_claims.select, which builds `local` from the skips list and nightly rows), off(), route_local(), ruleset(). cover_claims.py holds select() and is NOT in Touches; `.loop/regression-skips.tsv` holds 11 of the 12 rows (all but package-rows-tracked and cut-complete) as macOS-only, so GitHub's Linux run reports them SKIPPED. regression-pr.yml passes `REGRESSION_RUN_SKIPPED=package-rows-tracked`, so GitHub runs that one. The toy dev/toy/test-cover-skips.sh does not exist yet and is created here.

## Build steps (in order)

1. Toy dev/toy/test-cover-skips.sh with the rows below; each row's red run is recorded before its code change (GitHub only).
2. cover.py lane(): after select(), remove the 12 rows from `local` and take each from the head's GitHub check result when GitHub ran it and it passed; a row GitHub reports SKIPPED, failed, pending or absent is listed `unclaimed: <why>` by name and is never claimed as passed.
3. cover.py facts(): read `regression_runs` from origin/<base> after the fetch; a differing working-copy value prints `RUNS_DRIFT` naming both values and the fix; a fetch or read failure prints `RUNS_UNREAD`, never the mac lane; `mac` on the base keeps the local lane unchanged.
4. Rows in .loop/regression.tsv; the standard package line.

## Test for each done line (row seen red first, then green)

1. cover-skips-on-github: with a diff reaching a skips row, `local` has none of the 12; package-rows-tracked is claimed from GitHub's passing check; a macOS-only row reported SKIPPED is listed `unclaimed`; a head with no GitHub result for a row is not claimed; a pending or failed check is not claimed.
2. cover-runs-from-base: working copy `mac` over base `actions` prints `RUNS_DRIFT` naming both (RED today: it falls back to `RUNS` with no claim); base `actions` with the workflow present and passing checks records the claim from GitHub; an unfetchable base prints `RUNS_UNREAD`; `mac` on the base runs the local lane as before.
Every row that checks printed lines also needs the toy to exit 0 (enforced by another goal's tool; this goal reads its result).

## What could break

cover.py decides what qa, ship and pr claim on every goal: a bug claims a row GitHub never passed, or runs a lane that cannot record. Mitigation: the claim is never made without a passing GitHub check at the exact head, and `mac` keeps its old path.

## Out of scope

Making the 11 macOS-only rows runnable on GitHub (a macOS job or a Linux toy form: outside Touches), cover_claims.py, regression-skips.tsv, regression-pr.yml, and the gap-reader goal.

## PENDING

The 11 macOS-only rows (aut-email-secrets and ten ls-* rows) cannot have a pass recorded from GitHub's Linux run. Owner choices: a macOS job (outside Touches), not claiming them on a pull request, or accepting them as unclaimed by name (this plan).

Files: skills/workflow-delivery/scripts/cover.py, dev/toy/test-cover-skips.sh, .loop/regression.tsv
Lines: 150
Gates: none
Classes: none
