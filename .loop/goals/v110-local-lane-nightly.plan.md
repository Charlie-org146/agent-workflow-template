# Plan: v110-local-lane-nightly

Files: skills/workflow-regression/scripts/regression.py, dev/toy/test-lane-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv
Lines: 80
Gates: none
Classes: none

## Steps
1. regression.py cmd_run (~line 247, before the shard filter): when `args.reuse and args.tier and not ids`, remove the rows in `completion.off_pr(root)` from `todo` and print one line, `LEFT OUT n nightly rows (regression-limits.tsv; they still run in the nightly run): id, id`, only when n > 0. An explicit --ids list keeps naming every row it asks for (QUICK-5). The shard path is unchanged: its filter already drops the same rows, now harmlessly twice. Protected (security or private) rows stay in, as completion.off_pr already says. lane.py needs no edit, since lane_argv's command (`run land --reuse --tier goal`) already reaches this code; the nightly run (`run nightly` or L2, no --tier) is untouched, so nightly runs are unchanged. Check cover_claims.py's armed branch, which already says "less off_pr", agrees with the new set.
2. Toy dev/toy/test-lane-nightly.py: minimal env built from scratch (PATH, temp HOME, null global git config, GIT_TERMINAL_PROMPT=0; no network, no store variable), a tiny repo with two land rows and a regression-limits.tsv listing one as nightly; run `regression.py run land --reuse --tier goal` with a scripts-dir variable. Cases: (a) the nightly row is not run and the LEFT OUT line names it; (b) the other row runs; (c) `run nightly` still runs the nightly row; (d) an explicit --ids list keeps it. Red on main in a separate clone (TD3580) with its own FAIL line (case a), green after.
3. Row: regression.py add for the toy, then a named `red --break` proof run in a separate clone; relevel/risk/approved-row-changes through the tool. The rule-7 diff of the toy and rows goes to the console inbox with sha256 before commit.
4. PR notes: say that the per-row start line (runs.execute) and the qa-uses-its-own-lane-code risk are filed as dlf lines (v110-local-lane-nightly-break-1 and -break-2), and not built here.

## Risk
A nightly-listed row no longer runs in a goal's local lane; the CI shards already skip it and the nightly run still runs it. A protected row is never dropped.

## Tests
The new toy, test-config-lane.py and the existing lane toys that call `regression.py run ... --tier goal`, docs.py check, and the full test suite (exact command named in the PR notes).
