# Task 24 goal 2 (owner approved C550; page task-24-session-token-budget-DRAFT-2026-11-29.md sha256 e6ccff207ad21fd54ef474d1c1beae0a5c8d3b6653032fbd75cd1006c599c025): the session caps and the board.

- Slug: v110-session-budget-lines
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-monitoring/scripts, docs/wiki, dev/toy, .loop/tasks, skills/workflow-docs/scripts/spec_data.tsv, .loop/regression-relevel.tsv
- ETA: 390 active minutes (estimate 312m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a governor past 500k of context, then the board and the check-in say "snapshot and compact", and the session's snapshot is written by the tool.
2. Given a session past 2 times its role's usual tokens per hour, then it is flagged with both figures and goes on.
3. Given the weekly % on pace to run out before its reset, then the check-in says so and names the top 3 sessions by spend, with how each figure was measured.
4. Given BDGT-1, -3, -6, -7 and COST-4 as approved above, then the spec pages carry exactly that text, and each has a test row.
5. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
