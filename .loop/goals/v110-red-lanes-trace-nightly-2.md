# lanes-trace-nightly checks the planned rows, not the branch diff, so it passes on main (#6042)

- Slug: v110-red-lanes-trace-nightly-2
- Review: one
- Touches: dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv, .loop/regression-skips.tsv, dev/toy/approved-row-changes.tsv
- Searched: none needed; a fix to our own toy and test rows, with nothing outside to adopt (C2328).
- Touches added (goal.py touches by operation-mac): .loop/regression-red.tsv (C2341), .loop/regression-skips.tsv (C2607), dev/toy/approved-row-changes.tsv (C2611)
- ETA: 285 active minutes (estimate 226m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given any working copy of the repo, main included (HEAD equal to origin/main), when dev/toy/test-lanes-trace-nightly.py runs, then its pr and nightly cases read the level's planned rows (planned(LEVEL, None)[0]), not the diff-based todo. Every assertion, the 100-row floor and the lanes-trace-check check stay as they are.
2. A new land row, category defect, link https://github.com/Charlie-org146/agent-workflow-template/issues/6042, runs the toy in a throwaway clone of HEAD (its own .git; no ref in the shared repo moves) whose origin/main is HEAD, and requires both the toy's exit status 0 and its ALL PASS line. It is seen red on GitHub at a head that has the row and not the fix, and green at the fix head.
3. GitHub's checks pass at the fix head. After merge, row lanes-trace-nightly in main's first regression.yml push run is green; if it is not, #6042 is reopened. Existing tests and rows stay as they are apart from the toy's selection change named above.

## In this goal
- The toy's diff-free selection, the new defect row and its levels line.

## Not in this goal
- Any other change to tests, rows or known reds, except ONLY the new row's two owner-approved skip lines (.loop/regression-skips.tsv, C2607; dev/toy/approved-row-changes.tsv, C2611). Every assertion, the 100-row floor and the lanes-trace-check check stay as written, and a small selection still fails rather than being skipped.

## Classes

- a test change: dev/toy/test-lanes-trace-nightly.py's selection reads the planned rows, named for the console's rule-7 record; a new test row (defect, #6042) and its line in .loop/regression-relevel.tsv; one extra push and one dispatch for the seen-red step, each on top's GO.

## Rules every step keeps

- Seen-red step (C2296), each push and dispatch on operation-top's GO: (1) one extra push of a red head (the new row, without the fix) to this goal's own branch; (2) one dispatch of regression.yml on that branch with target set to the new row's id only; (3) `regression.py red <id> --off-platform --runner linux-ci --commit <red sha>`; (4) then the fix push. The PR notes name every extra push and dispatch.
- Rule 1: the new row's category is defect and its link is the full https issue URL; the PR body says "Fixes #6042".
- Rule 2: the new row requires the toy's exit status 0 as well as its printed line: the output is captured first (`out=$(...) && printf '%s\n' "$out" | grep -q ...`), never only `| tail -1 | grep`.
- Rule 3: every Touches line is in the committed goal file before the first push.
- Proof is GitHub's checks at the exact head, and the one dispatch above. Nothing runs locally (C2268).
- ETA history for the plan's step ETAs: a regression.yml dispatch took 20 to 24 min (11 of the last 12 dispatches, 2026-11-23); a regression-pr run took 24 to 27 min (52 min at most, last 12 runs).
- The by-hand PR open waits for operation-top's GO, after the private scan of the exact body text (C2221, R20).

## PR notes (the worker writes and commits this section in the goal file before the fix push)

- First line: the issue #6042 (https://github.com/Charlie-org146/agent-workflow-template/issues/6042); the PR body's first line "Fixes #6042" is written when the PR opens, after the row that links the issue is on the pushed head.
- The red head's sha, its extra push and its dispatch run id; the regression.py red record line; the fix head's sha (the fix head is ONE commit, the last pushed head, which carries both these notes and the fix; "at the fix head" means the PR's checks at its merge ref).
- The test and row changes by name, for the console's rule-7 record (see Classes).
- The console's rule-7 record C2339 (a), and that the toy reads the ids of planned(LEVEL, None)[0] (the planned rows' ids, no off filter).
- The rows not run here (route A): the not-run-here list read from regression.yml and the PR's checks at the fix head. The new row lanes-trace-nightly-main-6042 runs on GitHub and is skipped on machine lanes (exit-77 guard, C2607).
- The new row's two owner-approved skip lines (C2607, C2611), written by the build worker in the build commit: `lanes-trace-nightly-main-6042<TAB>exit-77 guard: runs on GitHub only; skipped on machine lanes (C2607)` in .loop/regression-skips.tsv and `skip:lanes-trace-nightly-main-6042<TAB>C2607, C2611<TAB>exit-77 guard: runs on GitHub only; skipped on machine lanes` in dev/toy/approved-row-changes.tsv (three non-empty cells, dev/toy/test-skip-list.py:39-40).
- The board.py note line, and any refusal line from the tool, word for word.
- Gap list (C2329): the PR body carries a "## Gap list" section before any merge ask. It lists every gap between the diff and the pages the change touches, or says "No gaps". A safety or privacy gap stops the merge and goes to operation-top at once.
- Gap lines the PR body's "## Gap list" carries from the plan's red-team pass 2b (goal-level, named here; nothing under "## Done lines" changes):
  1. Done lines 2 and 3 say "at the fix head"; the PR's checks run on the pull request's merge ref of that head, so "at the fix head" is read as the merge ref (the wording is frozen).
  2. DEL-19: done lines 2 and 3 are not in the "Given ... when ... then ..." form (frozen; a new goal would be needed to change them).
  3. DEL-28: no step carries a token budget, and the tool gave none for this plan.
  4. Existing rows with no exit check stay unchanged: the reader counted about 547 (any pipeline whose last stage is not the checked command); the plan's narrower count is about 300 (the command column piped into grep, with no pipefail and no captured out=$(...), counted by awk over the table's rows).
  5. The -1 goal (v110-red-lanes-trace-nightly) retire: the draft's freeze route names it; it is not a step of this plan and is the operation session's step.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

1. Read selection() in dev/toy/test-lanes-trace-nightly.py at the fix head. Expect: it reads planned(LEVEL, None)[0]; the floor and checks are unchanged from main.
2. Open the dispatch run the PR notes name for the red head. Expect: the new row failed.
3. Open the new row in the PR's checks at the fix head. Expect: it passed.
4. After merge, open main's first regression.yml push run. Expect: lanes-trace-nightly is green.
