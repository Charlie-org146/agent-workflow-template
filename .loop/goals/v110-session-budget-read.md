# Task 24 goal 1 (owner approved C550; page task-24-session-token-budget-DRAFT-2026-11-29.md sha256 e6ccff207ad21fd54ef474d1c1beae0a5c8d3b6653032fbd75cd1006c599c025): the per-session token reading.

- Slug: v110-session-budget-read
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-monitoring/scripts, dev/toy
- ETA: 300 active minutes (estimate 238m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a running session, when the 15-minute reader runs, then its model, effort, context size and tokens since the last reading are saved, with the source of each figure named (report or estimate).
2. Given the reader runs, then it starts no model call (BDGT-4), and a toy shows it is a script.
3. Given a platform with no per-session token report, then the figure is marked estimate, never shown as measured.
4. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
