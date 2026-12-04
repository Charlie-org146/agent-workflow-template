# No runner starts a skip-list row unless its caller names it, and test-codex.sh's live part calls a real Codex only when asked to by an explicit flag (C1975, C2491)

- Slug: v110-codex-live-opt-in
- Review: one
- Touches: skills/workflow-regression/scripts/runs.py, skills/workflow-regression/scripts/regression_rows.py, skills/workflow-release/scripts/promote.py, dev/toy/test-codex.sh, dev/toy/test-skip-list-not-started.py (new), .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv, .github/workflows/regression-pr.yml, skills/workflow-regression/scripts/lanes_cli.py, dev/toy/test-pr-reached.py, skills/workflow-delivery/scripts/cover.py, dev/toy/test-level-words.py
- Searched (C2249): in this repo, the row starter (runs.py:174-190, execute: every picked row starts, with no skip-list check), the existing screen that no runner calls (regression_rows.py:92-104, `ids --but-skips`), where the skip list is read today (cutgate.py:11-13, :26; regression.yml:581, :712: only when results are counted), the machine callers that start skip-list rows (lane.py:44-46 through tiers.py:53-54 and level_words.py:21-22; promote.py:141-163 from watch.py:355-363; review.py:208, :239-240), the row environment (actions.py:28-31, row_env keeps CODEX_BIN and CODEX_HOME), and the toy's live part (test-codex.sh:28, CODEX_HOME defaults to the real home's codex folder; :133-155, live_part; :235, `${CODEX_BIN:-codex}`; codexrun.py:18, CODEX-E01). Online: none run for this draft (no network). The goal builds no new tool; the plan step names an online search if a reviewer counts the screen as one.
- Adopts: the repo's own screen, `ids --but-skips` (regression_rows.py:92-104), called by the runner before a row starts, and the toy's own skip line and exit 77 (test-codex.sh:135, :240) for a live part that was not asked for.
Test row owed: skip-list-not-started, codex-live-asked-only.
- ETA: 455 active minutes (estimate 361m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a row listed in .loop/regression-skips.tsv that a run's level, reach or `--ids` selects, when `regression.py run` starts rows (any level, `--tier goal`, `--ids`, and so every machine goal lane, review.py gate's suite and a hand run), then the runner does not start that row's command unless the row's id is named in the environment value REGRESSION_RUN_SKIPPED (a comma list of ids). A row not started is reported SKIPPED with the reason "skip list", in the same result form as a row that exited 77, so cutgate.py and regression.yml count it exactly as today.
2. Given test-codex.sh run with `live` and no CODEX_LIVE=1 in its environment, when it runs, then the live part calls no codex binary at all (no `login status`, no `exec`), prints the skip line "SKIPPED: live: not asked for (CODEX_LIVE=1 runs it)", and the toy exits 77 when every other part passed. With CODEX_LIVE=1 the live part runs as today, but only with a CODEX_HOME the caller set; it never falls back to the home folder's codex folder (test-codex.sh:28 no longer supplies a default).
3. promote.py start names its skip-list ids in REGRESSION_RUN_SKIPPED when it starts them (promote.py:156-163), so the machine-only rows it exists to run at promotion still run there; it never sets CODEX_LIVE, so the codex-key-commands row runs only its non-live parts.
4. New land row skip-list-not-started, category defect, link: the issue this goal opens: given a toy repo whose skip list names a row whose command writes a marker file, when `regression.py run land` selects it with REGRESSION_RUN_SKIPPED unset, then the marker file is absent and the row is reported SKIPPED "skip list"; with the id named in REGRESSION_RUN_SKIPPED, the marker is present. New land row codex-live-asked-only, category defect, same link: given a stand-in codex first on PATH that writes a marker file when called, when `test-codex.sh live` runs with CODEX_LIVE unset, then the marker file is absent and the toy exits 77. Each row requires its toy's exit status and its last line (rule 2), and is seen red on GitHub at a head that has the rows and not the fix (C2296), recorded with `regression.py red <id> --off-platform --runner linux-ci --commit <red sha>`.
5. GitHub's checks pass at the fix head. Existing tests and rows stay as they are apart from the runner screen, the toy's live-part opt-in and promote.py's opt-in named above; row codex-key-commands keeps its command, its level and its skip-list line. After merge, main's first regression.yml push run is green for both new rows.

## In this goal
- The runner screen (done 1), the toy's live-part opt-in and CODEX_HOME default (done 2), promote.py's opt-in (done 3), the two new rows with their toy, levels lines and red record (done 4).

## Not in this goal
- Any run of a real Codex, at any step, on any machine or runner (C1975). The stand-in codex is a shell script the toy writes.
- Changing which rows are on the skip list, cutgate.py's counting, or regression.yml's results.
- Signing codex out on a machine (the owner's own, physical).
- Any repo other than this one.

## Classes

- A test change (dev/toy/test-codex.sh's live part becomes opt-in): the console's under C2467, recorded as stricter (C2491). The PR notes show the old and new bytes of test-codex.sh:28 and :233-236.
- A tool change (runs.py, regression_rows.py, promote.py), two new test rows, their levels lines and red record.

## Rules every step keeps

- C1975: nothing runs a real Codex. No step sets CODEX_LIVE=1. Until this goal merges, top's hold (C2491 (a)) stands: no machine goal lane, watch.py, promote.py, review.py gate, or `regression.py run` at L1, L2 or nightly or with skip-list ids on this repo.
- Every check of this goal runs on GitHub (the red dispatch and the PR's checks); nothing runs locally.
- Workers post nothing public (C2221). The issue, every push and the PR open wait for operation-top's GO, after the private scan of the exact text (R20).
- No hook bypass, no amend, rebase or reset.

## PR notes (the worker writes and commits this section in the goal file before the fix push)

- Issue: #6098, https://github.com/Charlie-org146/agent-workflow-template/issues/6098. The PR body says "Fixes #6098".
- Red head: 2bb2fc4a2ea0db0fe2955d0f6ce1d77e88cc91b2 (the two rows and their toy, without the fix), pushed once to this goal's branch. Dispatches of regression.yml on it, one per row id, each at headSha 2bb2fc4a2: run 47379567613 (target codex-live-asked-only) failure; run 47380207764 (target skip-list-not-started) failure. A first dispatch for skip-list-not-started, run 47379541388, was cancelled by the workflow's concurrency group and is not used; the owner approved the one repeat. Red record lines, as the tool wrote them: `SEEN RED codex-live-asked-only on 2026-12-04 (proved on linux-ci at 2bb2fc4a2)` and `SEEN RED skip-list-not-started on 2026-12-04 (proved on linux-ci at 2bb2fc4a2)`; in .loop/regression-red.tsv: `codex-live-asked-only	2026-12-04	linux-ci	2bb2fc4a2` and `skip-list-not-started	2026-12-04	linux-ci	2bb2fc4a2`. The tool also reformatted the red file: it dropped one blank line and added the final newline to the format-home line; every field of every existing line is unchanged (byte-checked by operation-mac).
- Fix head: the head of this branch when the fix is pushed (named in the PR body; the red record's commit is 2bb2fc4a2). The branch holds the red head and the fix as cherry-picked new commits, joined by a merge whose tree equals the fix line's head.
- Scope of the plan's reviews: the plan read's scope is the union named by the SCOPE line (C2516 (3b)): red-team-2's whole read of the plan at sha1 a73810d1 (52 of 52 lines) plus a rest-read by diff a73810d1..d419e0e4 (20 of 20 changed lines), together the whole committed plan d419e0e4. The plan record used the reply's unedited READ lines (the SCOPE line was agreed after the record).
- The console's C2467 record for the test-codex.sh change (recorded stricter, C2491): old line 28 `export CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"  # codex keeps its own sign-in there; HOME below is the toy's, with no private settings`; new line 28 `# CODEX_HOME has no default here (C1975): the live part uses the one the caller exported, and runs only with CODEX_LIVE=1` (plus one new header comment line). Old call `  live_part "${CODEX_BIN:-codex}"`; new: `  if [ "${CODEX_LIVE:-}" != 1 ]; then live_skip="not asked for (CODEX_LIVE=1 runs it)"`, `  elif [ -z "${CODEX_HOME:-}" ]; then live_skip="CODEX_HOME is not set (name a codex folder)"`, `  else live_part "${CODEX_BIN:-codex}"; fi`. Each toy that pins the PR workflow text has its old and new bytes in the diff: test-level-words.py (the six-sha tuple and its message) and test-pr-reached.py (the CLAIMS map gains the sixth key); neither assert was removed or loosened, and the three regression-pr fixtures are unedited. The cover pins one more reviewed text (cover.py: a sixth sha; the old five stay).
- Changes that differ from the approved start: (1) a skip-list row the runner holds back is reported SKIPPED with the reason text "skip list" (the form of an exit-77 row; only the reason text is new); (2) the pull request workflow names package-rows-tracked in REGRESSION_RUN_SKIPPED, so that row keeps running on GitHub; the 12 other skip-list rows are now held on pull request shards and print SKIPPED (skip list); (3) row codex-key-commands is stricter: it runs no part of the live toy unless CODEX_LIVE=1 and CODEX_HOME are set.
- Limit of the red proof: each new row's command captures the toy's output and prints only through grep, so the GitHub log shows "the row printed nothing; it exited 1" and cannot tell the intended red (marker file present, last line not ALL PASS) from a crash of the toy at the base (limit accepted, option (a)). The static trace is in the plan (step 7 and the red-head reasoning): at the base head the runner has no skip screen and test-codex.sh still runs live_part against the stand-in codex, so both markers are written; the same rows are expected green at the fix head, but a crash at the base is not ruled out.
- Rows not run by the PR's checks (the 13 ids of .loop/regression-skips.tsv): aut-email-secrets, codex-key-commands, grd7-round-cost, ls-judge-login, ls-log-bounded, ls-narrow-triggers, ls-nothing-in-repo, ls-plist, ls-private-no-workflow, ls-private-tick, ls-size-budget, ls-usage-steps, package-rows-tracked; of these package-rows-tracked still runs on pull request shards (named in REGRESSION_RUN_SKIPPED), and the other 12 are held with SKIPPED (skip list). The plan's text said "14" for the count; the file lists 13.

## Gap list

- Owed rows: skip-list-not-started and codex-live-asked-only (issue #6098), both added; both seen red on GitHub at 2bb2fc4a2; green is proved only by the PR's checks at the fix head and by main's first regression.yml push run after merge.
- Uncovered: other direct starters of a row command still run it without the skip screen: `regression.py red --break`, `level ID --retime`, the criteria check (`cmd_criteria`'s `passes`) and level_words.cover_unmet. Done 2 makes the toy safe whatever starts it; they are not widened here.
- Nested starters: completion.passes_again and levels_read.measured_run build their own row environment and still inherit REGRESSION_RUN_SKIPPED when it is set.
- A skip-list skip is a SKIPPED result with notrun false, as an exit-77 row is: a --live machine run lists it for "owed on another machine"; for the Mac-only rows (aut-email-secrets, the ls-* rows, grd7-round-cost) a Mac used to run them and now never will; this is new for them.
- The held rows count in the BUDGET "ran N of M" line and under a lane stop; cosmetic, left as is.
- Pre-existing failures: none was found or fixed by this goal; none was checked locally (GitHub's checks are the only runner).

## Verify by hand (the owner's own, optional; never proof)

1. Open the PR's checks at the fix head. Expect: rows skip-list-not-started and codex-live-asked-only passed.
2. Open dev/toy/test-codex.sh at the fix head. Expect: the live part starts with a check for CODEX_LIVE=1, and no line gives CODEX_HOME a default.
