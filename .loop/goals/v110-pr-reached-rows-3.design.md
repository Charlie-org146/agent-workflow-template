# Design: v110-pr-reached-rows-3

## Problem
Since 70793f3c9 (QUICK-5) the pull request runs every row but the skips rows (`regression.py ids --but-skips`). Task 23 goes back to the rows the change reaches at L0 and L1. Main's full run stays as it is.

## Approaches
- A (chosen): the generator (`lanes_cli.py` NARROW) goes back to `R="regression.py run @LEVELS@ --reuse --tier goal"` (L1 on an armed table), and regenerates regression-pr.yml. It keeps B=-1 (no 866 s budget), so no chosen row is left or cut. Cost: small; uses selection code that exists. Risk: a wrong reach map misses a row on the PR; main's full run catches it before promotion.
- B: make `ids` print the reached L0/L1 ids and keep `run --ids`. Cost: a second selection path. Risk: `--ids` skips the off_pr filter and keeps nightly rows, so it can drift from `run L1`. Rejected.

The old documents-only early exit is not restored: reach selection already decides, and docs rows must run on a docs change.

## What each done line needs
1. A toy: a change reaching one L0, one L1 and one L2 row, run with the generated line on shards and the tree job; L0 and L1 run, L2 doesn't.
2. New generator lines, plus the first comment line saying the reached rows run; regenerate the committed yml. `ids --but-skips` stays as a command.
3. Existing `cutgate.miss` prints "missed: <cause>" and "slowest rows:" when the run is over l1_minutes; the no-cut gate and B=-1 keep "every chosen row ran". Cover with a toy.
4. Terms 19 and 20 of dev/toy/test-local-schedule.sh become `grep -qxF` of the new generated lines. No other line changes (start item 1, o350).
5. regression.yml and its generator are untouched; a check shows no diff.

The cover claims only rows the pull request really runs (the goal's title): cover.py select() changes with the new workflow text and its sha pin.

## Decisions carried in
- The toy pins move with the same strictness (start items 1 to 11, o354).
- QUICK-5 and its test rows are rewritten to match.
- Security and private rows recorded L2 stay on the pull request.
- "missed:" prints only when the run is over l1_minutes.

## Open for the plan
- Rows the pull request does not run: the cover must not claim them.
- Whether regression-skips.tsv rows behave on a runner as before.

## Carried from -2 (TD3015, the smaller path)
WF_SHA keeps the four old texts for one cycle and gains the new one (five); the old texts get fixtures so their structure check stays tested. Two commits: (1) NARROW, the regenerated yml, terms 19/20, test-pr-reached; (2) cover.py, WF_SHA and the pin moves.
