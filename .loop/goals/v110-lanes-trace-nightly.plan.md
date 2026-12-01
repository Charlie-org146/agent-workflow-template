# Plan: v110-lanes-trace-nightly (TOY-ONLY, rewritten once on operation's ruling; owner o358 / C724)

Scope: a toy and its row only. NO change to `skills/workflow-regression/scripts/completion.py` or `.loop/regression-limits.tsv`. #6002's level rule (the PR run is `regression.py run L1 --reuse --tier goal`, L0 and L1 rows only) already keeps lanes-trace (level nightly, L2 in `.loop/regression-relevel.tsv`) off a pull request; this goal adds the proof.
Checked at head bf9a76dc3: `.github/workflows/regression-pr.yml` line 39 runs `run L1 ...`; `.loop/regression-relevel.tsv` line 83 gives lanes-trace level L2; `.loop/regression-limits.tsv` line 4 is `lanes-trace	1800 ...`; `.loop/regression-known.tsv` line 11 is the lanes-trace known line; completion.limit/off_pr exist (completion.py L13-39); old main 8cf65b35b ran every non-skip row on a PR shard (`ids --but-skips`).
Files: dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 120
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

## Build rules from plan-review pass 3 (plan f1c3167e, head ef97bc011) and red-team pass 1 (same read), one edit
- Whole ids only: the selection is split on whitespace/newlines and `"lanes-trace" in set` is tested; `lanes-trace-check`, `lanes-trace-hook-173` and the new `lanes-trace-nightly` are in it and must not trip the case.
- `pr` is never vacuous: it needs a non-empty selection of at least 100 rows that holds `lanes-trace-check`, and the old-text `ids --but-skips` selection must hold `lanes-trace` (the negative control for that branch). `pr` is RED on None (unarmed), on an empty list, and on a workflow whose run line matches neither form (message "unrecognized PR step").
- The branch is read from the committed workflow's own run line (a non-comment line holding `regression.py ids --but-skips`, or `regression.py run <LEVEL> --reuse --tier goal`); the level token is taken from that line, not hardcoded as L1, and the selection is computed with that token; a workflow that runs L2 therefore makes `pr` RED.
- Every tool call runs with cwd set to the tree under test (runs.chosen finds the level table from the cwd), and the toy asserts the table it used is that tree's `.loop/regression-relevel.tsv`.
- `rows`: compare the relevel table with the base's after removing exactly one line, the one for `lanes-trace-nightly` (assert exactly one such line); compare regression-limits.tsv and regression-known.tsv byte for byte after CRLF-to-LF; the known line's sha256 is computed on LF-normalized bytes. A missing base ref SKIPs locally but is a FAIL when the CI environment variable is set. `rows` is a guard, not a proof (origin/main is not 8cf65b35b: the table gained lines between them); the PR notes say so.
- `nightly` also reads the nightly workflow's run line and asserts it targets nightly or L2 (both hold lanes-trace).
- A crash in the tool call exits with its own message "tool failed rc=N" so a crash cannot look like the red; the PR notes quote the exact red line "lanes-trace is in the selection".
- The PR notes say that done line 3's "no assertion changes" is met: a new row adds an assertion and changes none. The toy is about 120 lines (the Lines: 90 estimate is raised to 120).

## Build rules from the red-team rerun (plan 3fa8cc1f, head ac882f78c): 5 MED + 1 LOW, build rules only (the sizing rule: no further read; the build's review checks these)
- The table assertion (the level table used is the tree's own) applies only on the level branch; the `ids --but-skips` branch needs no level table. On 8cf65b35b the red run prints exactly "lanes-trace is in the selection" and exits as a failure, never as a crash.
- The PR step is read from the shard step and the tree-job step only, trailing `# ...` comments stripped; exactly one matching selector line per step; zero or more than one makes `pr` RED ("unrecognized PR step"). The matched level line must contain `--reuse` and `--tier goal`, and no non-comment line of the PR workflow may run `regression.py run` at any other level.
- On the old-text branch the check is just "lanes-trace in the set", and its failure message is the one red line; the negative control (a selector that holds lanes-trace is caught) is a separate scratch-repo case, not an assertion inside the real run.
- `rows` compares with `git merge-base origin/main HEAD` (not the moving tip); the missing-ref FAIL applies only when `GITHUB_EVENT_NAME` is pull_request or push; elsewhere it SKIPs and the toy still ends ALL PASS.
- `rows` also compares `.loop/regression.tsv` with the base after removing exactly the one `lanes-trace-nightly` line.

## PR notes (to carry)
#6002's level rule already met done line 1; this goal adds the proof (a toy red on 8cf65b35b and green on today's main). completion.py and regression-limits.tsv stay untouched by the console's toy-only ruling (the goal's frozen Touches names them; .loop/regression-relevel.tsv is added to Touches through the tool). The red output on 8cf65b35b is quoted.

## PENDING
(none)
