# Design: v120-cover-skips

## Problem

cover.py claims a pull request's qa, ship and pr from GitHub's checks, but the 12 "skips" rows still run in the local lane, and when `regression_runs` in the working copy is not `actions` the whole claim falls back to a local lane silently (facts() code `RUNS`). Reading the code (not running it) shows a harder fact: the skips list `.loop/regression-skips.tsv` holds 11 of the 12 rows (aut-email-secrets and ten ls-* rows) because they are macOS-only and exit 77 on GitHub's Linux runner, so GitHub reports them SKIPPED and never has a pass to record. The 12th, package-rows-tracked, is run on a pull request through `REGRESSION_RUN_SKIPPED=package-rows-tracked` in regression-pr.yml; cut-complete is not on the skips list.

## Approaches

A. Within Touches (cover.py, the toy, regression.tsv): stop adding the 12 rows to `local`; claim a row from GitHub's check only when GitHub ran it (package-rows-tracked, cut-complete, anything not skipped), and for a row GitHub reports SKIPPED record `not claimed: skipped on GitHub` by name instead of running it locally. Add `RUNS_DRIFT` by reading `regression_runs` from origin/<base>. Cost low; done line 1's "records each from GitHub's check" holds only for rows GitHub runs, and the 11 macOS-only rows end unclaimed by name.
B. Also make the 11 macOS-only rows runnable on GitHub (a macOS job in regression-pr.yml or a Linux form of the toy). Touches .github/workflows/, skips-list and the toy files: outside Touches, trips cover.py's own GHDIR guard, and costs macOS runner minutes on every pull request. Needs the owner.
C. Drop the 11 rows from the claim entirely as "proved by the nightly or Mac run". Changes what qa proves: owner's call.

## Chosen

A, with the gap named in the plan as a PENDING for the owner (B or C decide whether the 11 rows are ever proven on a pull request). Reason: A is the only one inside the frozen Touches and it never claims a row GitHub did not pass. Note cover_claims.py (where select() builds `local`) is not in Touches; the plan reaches the same effect from cover.py's lane() by emptying `local` for these rows.

## What each done line needs

1. cover.py: for the 12 rows, no local run; claim from the head's GitHub check where one passed; else name the row `unclaimed` (never claimed unseen).
2. cover.py facts(): `regression_runs` read from origin/<base>; a differing working-copy value gives a named `RUNS_DRIFT` claim line; `mac` keeps the local lane.
3. The standard package line. Toy dev/toy/test-cover-skips.sh with rows in .loop/regression.tsv, each seen RED first, GitHub only.

## Open questions

- PENDING (owner): the 11 macOS-only rows cannot pass on GitHub: B (macOS job, outside Touches) or C (not claimed on a pull request) or accept A as is.
- Where `lane()` can empty `local` without editing cover_claims.py (to be read in the build).
