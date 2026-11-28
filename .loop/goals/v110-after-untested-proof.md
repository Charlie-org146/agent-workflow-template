# Task 21 (owner o1183), goal 1, Prove main after the merges: tasks 20 and 3 landed on main without their test runs; this goal proves main as it stands and names every finding. It changes no code.

- Slug: v110-after-untested-proof
- Review: one
- Touches: .loop/goals
- ETA: 265 active minutes (estimate 210m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. One full test run of main after both merges: GitHub's scheduled full run (every row except the skips list), plus the local run of the skips rows on the Mac. Every red row is named.
2. Each red row that fails on main after the merges and passed before them (on ab24021ef) gets an issue naming the merged commit that broke it.
3. The docs check runs on main, and every finding is named.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
