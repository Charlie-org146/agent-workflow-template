# How we build, part 2: a defect fix needs its test, printed lines need success, and each step's reads are declared (v1.2.0, #6077, #6032 where it bears)

- Slug: v120-how-we-build-2
- Review: one
- Touches: skills/workflow-monitoring/scripts/pool.py, skills/workflow-delivery/scripts/reads.py, skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-regression/scripts/regression.py, skills/workflow-health/scripts/health.py, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv, docs/wiki
- Owner of the rules: this goal is the one owner of the defect test and printed lines (the owner's rules 1 and 2). Goal v120-how-we-build-1 owns rules 3, 4 and 5 and stays out of this goal; each goal keeps only a line saying it reads the other's tool results.
- Searched (the owner's rule 5): in this repo, `pool.pr_owed` (skills/workflow-monitoring/scripts/pool.py:367) already refuses a goal that says "Fixes #N" when no defect row names #N, ran green and was seen red; `goal_steps.py:214` calls it at `pr`; `defects.py` and health's defect_rows (health.py:131) check closed issues after the fact; `reads.py` records and gates a reviewer's `READ:` line; `lanes_cli.py check` already validates each row's `# reads:` declarations. On origin: `loop/v110-fast-reads` (goal and plan files only, 66 lines) and `loop/v110-fast-reads-decl` (24 declaration fix lines in 17 toys, one row fix, 2 goal files). Online (to be re-confirmed by the worker before it builds, see Plan step 1): shell `set -o pipefail` and the POSIX rule that a pipeline's status is its last command's, ShellCheck (its "pipeline masks status" check), and `pytest-testmon` / Bazel-style affected-test selection for the reads half.
- Adopts: for the reads half, the already built `loop/v110-fast-reads-decl` commits (cherry-picked, not rewritten). For rule 1, the existing `pr_owed` gate, extended rather than replaced. For rule 2, the `out=$(...) && printf | grep` form the repo's rows already use (see the v110-red-cut-complete-2 goal's Rule 2), checked by a small linter inside regression.py `add`; ShellCheck is not adopted: it is a new dependency, it does not know our row format, and its pipeline rule does not tell a toy line from any other pipe. Building our own linter is limited to that one row-shape check, with that stated reason.
- No `-trace` sibling: a "-trace" branch was named, but origin has no `loop/v110-fast-reads-trace` (the only trace branches are `known-red-w9-trace`, `v110-lanes-trace-nightly`, `v110-red-lanes-trace-nightly-2`, unrelated lanes work). #6077 lists `v110-fast-reads-trace` as unbuilt, so it is written fresh in goal v120-how-we-build-3: no prior branch is used. The worker of v120-how-we-build-3 reads any local -trace work first, read only.
- ETA: 270 active minutes (estimate 216m plus a 25% margin). Basis: the decl branch was sized at 310 with its work built; the two new gates are about 60 lines each plus toys. The trace part (about 120m more) is goal v120-how-we-build-3.
- Schedule: due 2026-12-07 end of day Pacific; building is planned to start about 13:45 on 2026-12-06. This goal commits to rules 1 and 2 plus the decl cherry-pick (216m estimate, 270m with margin). The trace part is its own goal, v120-how-we-build-3, in the same task, drafted and frozen later and last in v1.2.0's cut order; it ships only if it fits.

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a goal whose text or PR body closes a defect issue (Fixes, Closes, Resolves #N), when the review step records its result, then the review is refused unless a row of category defect names #N, passed, and was seen red; the same check `pr_owed` makes at `pr` now also runs at review. The reviewer's CHECK row for it is kind `defect-test`. A goal that closes no defect issue is unaffected.
2. Given a regression row whose command checks a toy's printed lines (a grep, tail or match on its output), when `regression.py add` or health's Tests group reads it, then the row is refused with PRINTED_LINES_NO_EXIT unless the same command also requires the toy's exit status 0 (the captured form `out=$(...) && printf '%s\n' "$out" | grep -q ...`, or `set -o pipefail`). Rows that predate this goal and fail the check are listed in .loop/regression-relevel.tsv by id, not edited here; rows listed in .loop/regression-relevel.tsv are reported by health, not refused; new rows must pass.
3. Given the rows of `loop/v110-fast-reads-decl`, then `lanes_cli.py check` reports zero declaration problems on main, as that goal's own frozen line 1 says.
4. Given the package, then every script stays under 20,480 bytes and none newly crosses 19,000, no test is loosened, no existing row turns red, and committed text names no private value.

## In this goal
- Rule 1 at review: extend `pool.pr_owed` to be callable from the review step; a `defect-test` CHECK kind in reads.py/goal_steps.py.
- Rule 2: a row-shape check in regression.py `add` and one health Tests rule with a negative control.
- Reads: cherry-pick `loop/v110-fast-reads-decl`. The trace part (declare, then prove by trace) is goal v120-how-we-build-3.

## Not in this goal
- Rules 3, 4 and 5 (goal v120-how-we-build-1); any edit to rows that predate this goal beyond listing them; the selector narrowing that belongs to split-import-component; Codex, mend.py, any local test lane.

## Who keeps each rule today, the tool that enforces it, and the slip refused

| Rule | Kept today by | Enforced by (this goal) | Test, seen RED first |
|---|---|---|---|
| 1 Defect fix needs its test | `pr_owed` at `pr` (a tool) and the reviewer by habit; health reads closed issues afterwards | the same `pr_owed` check at review, plus the `defect-test` CHECK kind | a toy: a goal that says "Fixes #N" with no defect row is refused at review; red at a head with the toy and not the gate, green at the gate head. The row's category is defect and its link names this goal's issue |
| 2 Printed lines need success | the worker, by hand (noted per goal); no tool | the row-shape check in `regression.py add` and health Tests | a toy: a row `bash toy.sh 2>&1 \| grep -q PASS` is refused; the captured form with exit status passes; a toy that prints PASS then exits 1 is refused by the new row; red first on GitHub |
| 3 (reads) Each step declares what it reads | `lanes_cli.py check` for rows only; nothing for steps | decl cherry-pick; the trace part is goal v120-how-we-build-3 | the existing `lanes_cli.py check` toy (decl); the trace toy (step reads a file it did not declare, refused) is in goal v120-how-we-build-3 |

Each test row is seen red on GitHub (one dispatch at the red head, then at the fix head, each on the console's word), never locally.

## Plan (sketch; the worker's plan file refines it)
Parallel start: steps 1, 2 and 4 (the search, the decl cherry-pick, and rule 2 in regression.py and health.py) may start at once. Step 3 (rule 1, in reads.py and goal_steps.py) waits until goals v120-how-we-build-1 and v120-goal-records have merged, and is rebased on them. Before then this goal touches none of those goals' files. Row tables shared with other goals merge by keeping both sides.
1. Re-run the online search (pipefail, ShellCheck, affected-test tools) and record the result under Adopts. Re-read both origin branches against current main; if decl no longer applies cleanly, say so and stop.
2. Cherry-pick the decl commits. No rewrite.
3. Rule 1: expose `pr_owed` to review; add the CHECK kind; toy and row (defect, link = this goal's issue).
4. Rule 2: the linter and its health rule with a negative control; list the existing failing rows by id (the count is measured then; a crude grep of today's table finds many pipe-only rows, so expect a long list, not a mass edit).

## Rules every step keeps

- The owner's rule 1: a defect row names its issue and the PR says "Fixes #N" for each.
- The owner's rule 2: every new row that checks printed lines also requires exit status 0, captured first.
- The owner's rule 3 (goal v120-how-we-build-1 owns it): every Touches line is in the committed goal file before the first push.
- Nothing runs locally; proof is GitHub's checks at the exact head and the two dispatches above.
- No private names, paths, emails or secrets in committed text; `private.py scan` is clean before any PR text.

## PR notes

- A break to name: after a worktree-guard refusal, an earlier session wrote this goal's worktree by shell. Commit 36c7898d was then pushed inside 36871d01. Nothing is reverted.
- Seen red: the -red run 47712321513, where the two planted rows FAIL at their claim.
