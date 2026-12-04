# No runner starts a skip-list row unless its caller names it, and test-codex.sh's live part calls a real Codex only when asked to by an explicit flag (C1975, C2491)

- Slug: v110-codex-live-opt-in
- Review: one
- Touches: skills/workflow-regression/scripts/runs.py, skills/workflow-regression/scripts/regression_rows.py, skills/workflow-release/scripts/promote.py, dev/toy/test-codex.sh, dev/toy/test-skip-list-not-started.py (new), .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv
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

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
