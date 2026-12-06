# How we build, part 2: a defect fix needs its test, printed lines need success, and each step's reads are declared (v1.2.0, #6077, #6032 where it bears)

- Slug: v120-how-we-build-2
- Review: one
- Touches: skills/workflow-monitoring/scripts/pool.py, skills/workflow-delivery/scripts/reads.py, skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-regression/scripts/regression.py, skills/workflow-health/scripts/health.py, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv, docs/wiki
- ETA: 330 active minutes (estimate 264m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a goal whose text or PR body closes a defect issue (Fixes, Closes, Resolves #N), when the review step records its result, then the review is refused unless a row of category defect names #N, passed, and was seen red; the same check `pr_owed` makes at `pr` now also runs at review. The reviewer's CHECK row for it is kind `defect-test`. A goal that closes no defect issue is unaffected.
2. Given a regression row whose command checks a toy's printed lines (a grep, tail or match on its output), when `regression.py add` or health's Tests group reads it, then the row is refused with PRINTED_LINES_NO_EXIT unless the same command also requires the toy's exit status 0 (the captured form `out=$(...) && printf '%s\n' "$out" | grep -q ...`, or `set -o pipefail`). Rows that predate this goal and fail the check are listed in .loop/regression-relevel.tsv by id, not edited here; rows listed in .loop/regression-relevel.tsv are reported by health, not refused; new rows must pass.
3. Given the rows of `loop/v110-fast-reads-decl`, then `lanes_cli.py check` reports zero declaration problems on main, as that goal's own frozen line 1 says.
4. Given the package, then every script stays under 20,480 bytes and none newly crosses 19,000, no test is loosened, no existing row turns red, and committed text names no private value.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
