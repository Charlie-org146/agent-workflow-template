# lanes-trace-nightly checks the planned rows, not the branch diff, so it passes on main (#6042)

- Slug: v110-red-lanes-trace-nightly-2
- Review: one
- Touches: dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv, .loop/regression-skips.tsv, dev/toy/approved-row-changes.tsv
- Searched: none needed; a fix to our own toy and test rows, with nothing outside to adopt (C2328).
- Touches added (goal.py touches by operation-mac): .loop/regression-red.tsv (C2341), .loop/regression-skips.tsv (C2607), dev/toy/approved-row-changes.tsv (C2611); C2644: no line is added to .loop/regression-skips.tsv, the file stays in Touches
- ETA: 285 active minutes (estimate 226m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given any working copy of the repo, main included (HEAD equal to origin/main), when dev/toy/test-lanes-trace-nightly.py runs, then its pr and nightly cases read the level's planned rows (planned(LEVEL, None)[0]), not the diff-based todo. Every assertion, the 100-row floor and the lanes-trace-check check stay as they are.
2. A new land row, category defect, link https://github.com/Charlie-org146/agent-workflow-template/issues/6042, runs the toy in a throwaway clone of HEAD (its own .git; no ref in the shared repo moves) whose origin/main is HEAD, and requires both the toy's exit status 0 and its ALL PASS line. It is seen red on GitHub at a head that has the row and not the fix, and green at the fix head.
3. GitHub's checks pass at the fix head. After merge, row lanes-trace-nightly in main's first regression.yml push run is green; if it is not, #6042 is reopened. Existing tests and rows stay as they are apart from the toy's selection change named above.

## In this goal
- The toy's diff-free selection, the new defect row and its levels line.

## Not in this goal
- Any other change to tests, rows or known reds, except ONLY the new row's one owner-approved line (dev/toy/approved-row-changes.tsv, C2611; C2644 dropped the .loop/regression-skips.tsv line). Every assertion, the 100-row floor and the lanes-trace-check check stay as written, and a small selection still fails rather than being skipped.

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

- Issue #6042 (https://github.com/Charlie-org146/agent-workflow-template/issues/6042). The PR body's first line "Fixes #6042" is written when the PR opens, after the row that links the issue is on the pushed head.
- The fix head is ONE commit, the last pushed head, which carries both these notes and the fix; "at the fix head" means the PR's checks at its merge ref. The fix head's own sha cannot sit in a commit it names, so the PR body carries the pushed head's sha.
- Seen red (C2296): the red head is `1d63d94431573a8658259e40d0a7a5f40ab40df6` (the row, its levels line and its two skip lines, without the fix; C2644 later drops the skips-file line); it is on this goal's own branch (the extra push). The dispatch of regression.yml with target `lanes-trace-nightly-main-6042` is run 47416063871 at that head; operation-mac reports it red with "selection too small" and "FAILED: nightly, pr". The headSha check (`gh run view <run id> --json headSha` equal to the red sha) is operation-top's read-only step 3(b2); this worker did not run it and states no result for it. The record line written by `regression.py red lanes-trace-nightly-main-6042 --off-platform --runner linux-ci --commit 1d63d94431573a8658259e40d0a7a5f40ab40df6` is in .loop/regression-red.tsv: `lanes-trace-nightly-main-6042<TAB>2026-12-04<TAB>linux-ci<TAB>1d63d94431573a8658259e40d0a7a5f40ab40df6`, and the row's seen_red in .loop/regression.tsv is 2026-12-04.
- The test and row changes by name, for the console's rule-7 record (see Classes): dev/toy/test-lanes-trace-nightly.py, selection() only, two lines (toy:96-97); a new row lanes-trace-nightly-main-6042 (land, defect, link #6042) in .loop/regression.tsv with its levels line in .loop/regression-relevel.tsv; the red record line in .loop/regression-red.tsv; the row's one owner-approved line (C2611; C2644 drops the .loop/regression-skips.tsv line, because the runner honours that list on GitHub too and would SKIP the row): `skip:lanes-trace-nightly-main-6042<TAB>C2607, C2611<TAB>exit-77 guard: runs on GitHub only; skipped on machine lanes` in dev/toy/approved-row-changes.tsv (three non-empty cells, dev/toy/test-skip-list.py:39-40).
- The console's rule-7 record C2339 (a): "the toy's selection reads planned(LEVEL, None)[0], not the diff todo. Assertions, the 100-row floor and the lanes-trace-check check stay unchanged. New defect row #6042 and its relevel line. APPROVED, a test change[...]". It stands only if the diff matches the lines below. The owner-approved loosening C2405 (owner typed "lanes-2 widen ok") covers toy:112 and toy:145, which pass more easily; no other check weakens.
- toy:96 and toy:97, old and new bytes (4-space indent each).
  Old toy:96: `    assert 'planned("L1", None)' in base_plan, "cover_claims.PLAN no longer holds the level word this toy replaces"`
  New toy:96: `    assert 'pr = [k for k in planned("L1", None)[1][0] if k not in off]' in base_plan, "cover_claims.PLAN no longer holds the pr line this toy replaces"`
  Old toy:97: `    plan = base_plan.replace('planned("L1", None)', 'planned("%s", None)' % level)`
  New toy:97: `    plan = base_plan.replace('pr = [k for k in planned("L1", None)[1][0] if k not in off]', 'pr = [r["id"] for r in planned("%s", None)[0]]' % level)`
  toy:98 stays as written.
- The toy reads the ids of planned(LEVEL, None)[0], with no off filter. The 100-row floor and the lanes-trace-check check now run over every L0/L1 row of the record that is not draft or covered (36 covered rows are dropped) plus every security or private row at any level. The pr case's docstring (toy:8-9), selection()'s docstring (toy:86) and row 903's description describe a diff-based reach the toy no longer computes (those texts stay, done line 3), so the pr case is an upper bound over the level word, no longer a computation of what a pull request runs.
- The rows not run here (route A): the 13 ids of .loop/regression-skips.tsv read at the fix head (aut-email-secrets, codex-key-commands, grd7-round-cost, ls-judge-login, ls-log-bounded, ls-narrow-triggers, ls-nothing-in-repo, ls-plist, ls-private-no-workflow, ls-private-tick, ls-size-budget, ls-usage-steps, package-rows-tracked), and cut-complete apart as off the pull request by regression-limits.tsv, not local-only. The new row is not on the skip list (C2644): it runs on GitHub, and on a machine lane its exit-77 guard skips it; it proves nothing on a machine lane.
- The board.py note line, and any refusal line from the tool, word for word: none yet; the line (with the PR url and head) is written when the PR opens.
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
