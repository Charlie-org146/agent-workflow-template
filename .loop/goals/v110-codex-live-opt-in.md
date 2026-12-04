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

- First line: the issue this goal opens, by number and full URL.
- The red head's sha, its dispatch run id, and the two red record lines; the fix head's sha.
- The console's C2467 record for the test-codex.sh change, with its old and new bytes.
- Rows not run by the PR's checks, by id.

## Verify by hand (the owner's own, optional; never proof)

1. Open the PR's checks at the fix head. Expect: rows skip-list-not-started and codex-live-asked-only passed.
2. Open dev/toy/test-codex.sh at the fix head. Expect: the live part starts with a check for CODEX_LIVE=1, and no line gives CODEX_HOME a default.
