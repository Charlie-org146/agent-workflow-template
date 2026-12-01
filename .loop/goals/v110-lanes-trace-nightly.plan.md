# Plan: v110-lanes-trace-nightly (TOY-ONLY, rewritten once on operation's ruling; owner o358 / C724)

Scope: a toy and its row only. NO change to `skills/workflow-regression/scripts/completion.py` or `.loop/regression-limits.tsv`. #6002's level rule (the PR run is `regression.py run L1 --reuse --tier goal`, L0 and L1 rows only) already keeps lanes-trace (level nightly, L2 in `.loop/regression-relevel.tsv`) off a pull request; this goal adds the proof.
Checked at head bf9a76dc3: `.github/workflows/regression-pr.yml` line 39 runs `run L1 ...`; `.loop/regression-relevel.tsv` line 83 gives lanes-trace level L2; `.loop/regression-limits.tsv` line 4 is `lanes-trace	1800 ...`; `.loop/regression-known.tsv` line 11 is the lanes-trace known line; completion.limit/off_pr exist (completion.py L13-39); old main 8cf65b35b ran every non-skip row on a PR shard (`ids --but-skips`).
Files: dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv
Lines: 90
Gates: none
Classes: none

## Build steps
1. `dev/toy/test-lanes-trace-nightly.py` (new, with a `# reads:` header naming the files it reads). It reads the committed `.github/workflows/regression-pr.yml` of the tree it runs in and works out what a pull request selects with the tool's own commands, never by a copy of the rule:
   - if the shard step selects by `ids --but-skips` (the old text), the PR selection is the output of `regression.py ids --but-skips` (every non-skip row); otherwise it is the plan the step runs, `regression.py run L1 --reuse --tier goal` with no lane record (the `cover_claims.PLAN` form, rows the PR would run);
   - case `pr`: lanes-trace is not in that selection (so on no shard of the 8 and not in the tree job, since a shard runs a slice of the selection and the tree job the tree rows of it); the case also checks the 8 shard cells and the tree job each list no lanes-trace;
   - case `nightly`: the nightly selection (`run nightly`'s plan) still holds lanes-trace; `completion.limit(root, "lanes-trace", 200)` is 1800; the known line for lanes-trace in `.loop/regression-known.tsv` is byte-identical to the line pinned in the toy (its sha256);
   - case `rows`: no other row's level, limit or selection changed: the limits file and relevel table lines for every other row are as in `git show origin/main:` (the toy compares the working tree with the base's text for those two files and the known file).
2. Run the toy on a clean archive of main 8cf65b35b (the old text) and see `pr` RED; run it on the goal head and see ALL PASS. Keep both outputs for the PR notes. (Windows-only reds on this box are compared with main as usual.)
3. `.loop/regression.tsv`: one land row `lanes-trace-nightly` (goal v110-lanes-trace-nightly:1) that runs the toy and needs `ALL PASS`, with `seen_red` set from step 2's red run, and the sibling line in `.loop/regression-relevel.tsv` that the tool requires for a new row (checked at build).
4. Run the toy, the new row, test-move-only.py and test-skip-list.py (unchanged, must stay green); package `--static`; `docs.py check --own`.

## Tests per done line
- Line 1: toy case `pr`, red on 8cf65b35b, green on the goal head.
- Line 2: toy case `nightly` (nightly selection, 1800 limit, known line pinned).
- Line 3: toy case `rows`; no other file changes (`git diff --name-only` is the toy, the two row tables and the goal files).
- Line 4: the package line.

## What could break
- The toy depends on `regression.py ids` and the PLAN form: it uses only the tool's commands, so a rename shows as a red toy.
- A row id in the table colliding with the new id: checked at build.
- The toy is slow if it runs the full plan 9 times: it runs the plan once and splits the list.

## Out of scope
completion.py, regression-limits.tsv, regression-known.tsv, any other row, approved-row-changes.tsv.

## PR notes (to carry)
#6002's level rule already met done line 1; this goal adds the proof (a toy red on 8cf65b35b and green on today's main).

## PENDING
(none)
