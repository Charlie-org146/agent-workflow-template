# Plan: v110-lanes-trace-nightly (TOY-ONLY, rewritten once on operation's ruling; owner o358 / C724)

Scope: a toy and its row only. NO change to `skills/workflow-regression/scripts/completion.py` or `.loop/regression-limits.tsv`. #6002's level rule (the PR run is `regression.py run L1 --reuse --tier goal`, L0 and L1 rows only) already keeps lanes-trace (level nightly, L2 in `.loop/regression-relevel.tsv`) off a pull request; this goal adds the proof.
Checked at head bf9a76dc3: `.github/workflows/regression-pr.yml` line 39 runs `run L1 ...`; `.loop/regression-relevel.tsv` line 83 gives lanes-trace level L2; `.loop/regression-limits.tsv` line 4 is `lanes-trace	1800 ...`; `.loop/regression-known.tsv` line 11 is the lanes-trace known line; completion.limit/off_pr exist (completion.py L13-39); old main 8cf65b35b ran every non-skip row on a PR shard (`ids --but-skips`).
Files: dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 90
Gates: none
Classes: none

## Build steps
1. `dev/toy/test-lanes-trace-nightly.py` (new, with a `# reads:` header naming the files it reads). It reads the committed `.github/workflows/regression-pr.yml` of the tree it runs in and works out what a pull request selects with the tool's own commands, never by a copy of the rule:
   - if the shard step selects by `ids --but-skips` (the old text), the PR selection is the output of `regression.py ids --but-skips` (every non-skip row); otherwise it is the plan the step runs, `regression.py run L1 --reuse --tier goal` with no lane record (the `cover_claims.PLAN` form, rows the PR would run);
   - case `pr`: lanes-trace is not in that selection (so on no shard of the 8 and not in the tree job, since a shard runs a slice of the selection and the tree job the tree rows of it); the case also checks the 8 shard cells and the tree job each list no lanes-trace;
   - case `nightly`: the nightly selection (`run nightly`'s plan) still holds lanes-trace; `completion.limit(root, "lanes-trace", 200)` is 1800; the known line for lanes-trace in `.loop/regression-known.tsv` is byte-identical to the line pinned in the toy (its sha256);
   - case `rows`: no other row's level, limit or selection changed: the limits file and relevel table lines for every other row are as in `git show origin/main:` (the toy compares the working tree with the base's text for those two files and the known file).
2. Run the toy in a git worktree or clone of main 8cf65b35b (the old text; a git archive has no .git, so it is NOT an archive) with the toy copied in, `pr` alone, and see `pr` RED with the line "lanes-trace is in the selection" (save that output under the notes folder for the PR notes); run it on the goal head and see ALL PASS. Keep both outputs for the PR notes. (Windows-only reds on this box are compared with main as usual.)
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

## Folds from the counted read (plan 2dc1c448, head b5e96cbc6): 4 MED, LOW rules
- MED (unarmed): when the plan's `pr` is None (the table is not armed here), case `pr` is RED with the line "unarmed: no PR selection to prove", never an empty list that passes.
- MED (red run): the red run on 8cf65b35b uses a git worktree or clone of that commit (it needs .git and a merge base), with the toy copied in; it runs `pr` alone through the `ids --but-skips` branch, and the red must show "lanes-trace is in the selection", not a crash.
- MED (`rows` base): `rows` compares the limits, relevel and known files with the base ref text `origin/main` when that ref exists (the pull request and the push run have fetch-depth 0); on a missing ref it prints SKIP (no base ref) and does not fail; both sides are newline-normalized (CRLF to LF) before comparing. After main equals the tree the case is trivially green; the red-first proof is `pr`, not `rows`.
- MED (Touches): the goal's frozen Touches line names completion.py and regression-limits.tsv, which this plan leaves untouched, and does not name .loop/regression-relevel.tsv, which gets one line; the PR notes say so.
- Exact sibling line for the relevel table: `lanes-trace-nightly<TAB>land<TAB>L1<TAB>none<TAB><TAB><TAB><TAB>default<TAB>`. No approved-row-changes line is needed for an added row (checked: only changed, removed, skip, known, limit and nightly entries have them); the existing lanes-trace lines there stay.
- Skips and endings: a skipped `rows` prints SKIP (no base ref) and the toy's last line is still ALL PASS (skips named above it); the relevel sibling line takes its neighbours' line ending; the unarmed state is forced in the toy by a scratch repo with no armed table (the negative control for the `pr` None case).
- LOW rules: the toy has a `# windows: ok` header (git and regression.py run with sys.executable, no shell, files read in binary or newline-normalized); the row command is `python3 dev/toy/test-lanes-trace-nightly.py 2>&1 | tail -1 | grep -qx "ALL PASS"`; the shard/tree check is a sanity check over the selection, kept small; the toy's comment says the L1 text excludes lanes-trace by level alone (off_pr adds nothing for it); test-move-only.py is `# windows: skip` here, so step 4 shows a skip for it, compared with main.

## PR notes (to carry)
#6002's level rule already met done line 1; this goal adds the proof (a toy red on 8cf65b35b and green on today's main). completion.py and regression-limits.tsv stay untouched by the console's toy-only ruling (the goal's frozen Touches names them; .loop/regression-relevel.tsv is added to Touches through the tool). The red output on 8cf65b35b is quoted.

## PENDING
(none)
