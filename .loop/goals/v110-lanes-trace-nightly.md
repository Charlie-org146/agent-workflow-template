# lanes-trace runs nightly only, never on a pull request (owner C724, replacing o1197 for this row)

- Slug: v110-lanes-trace-nightly
- Review: one
- Touches: skills/workflow-regression/scripts/completion.py, .loop/regression-limits.tsv, dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv
- ETA: 305 active minutes (estimate 241m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a pull request's row selection, then lanes-trace is not in it, on any shard or the tree job; a toy shows it, seen red on today's code (main 8cf65b35b, where it IS selected).
2. Given the nightly run, then lanes-trace still runs with its own 1,800 s limit, and its known line in .loop/regression-known.tsv is unchanged.
3. No other row's selection, level or limit changes, and no assertion changes.
4. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
