# Pull requests run only the regression rows their change reaches (L0 and L1, not L2), the cover claims only rows the PR ran, they report what they missed, and main's full run is unchanged (task 23; supersedes v110-pr-reached-rows-2, TD3041/C524).

- Slug: v110-pr-reached-rows-3
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-regression/scripts/lanes_cli.py, .github/workflows/regression-pr.yml, dev/toy/test-local-schedule.sh, docs/wiki/spec-QUICK.md, skills/workflow-delivery/scripts/cover.py, dev/toy/test-cover.sh, dev/toy/test-cover-pr.sh, dev/toy/test-cover-lane.sh, dev/toy/test-cut-complete.py, dev/toy/test-github-tests.py, dev/toy/test-l1-pr.py, dev/toy/test-l1.py, dev/toy/test-level-words.py, dev/toy/test-shard-balance.py, dev/toy/test-shard-budget.py, skills/workflow-delivery/scripts/sizing_rules.py, dev/toy/test-pr-reached.py, .loop/regression-relevel.tsv, docs/wiki/Tests.md, dev/toy/regression-pr-every-row.fixture.txt, dev/toy/regression-pr-every-row-9dba.fixture.txt, skills/workflow-regression/scripts/regression_rows.py, skills/workflow-delivery/scripts/cover_claims.py
- ETA: 285 active minutes (estimate 225m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a change that reaches one L0 row, one L1 row and one L2 row, when its pull request runs, then the L0 and L1 rows run and the L2 row doesn't.
2. Given the generated regression-pr.yml, then it selects the reached rows (not `ids --but-skips`), and its first comment line says so.
3. Given the pull request run ends, then it prints "missed: <cause>" with its three slowest rows, and every chosen row ran.
4. Given the toy assertions that pin the generated runner lines (test-local-schedule.sh terms 19/20), then they pin the reached-row lines again. Nothing else in them is loosened.
5. Given main's full run, then it still runs every row and gates promotion (unchanged).

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
