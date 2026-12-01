# the hourly email and the page email look like the approved example, in full: a plain-text body that reads on a phone, and an attached HTML file with real tables

- Slug: hourly-email-match-example
- Review: one
- Touches: skills/workflow-monitoring, docs/wiki/spec-BOARD.md, skills/workflow-docs/scripts/spec_data.tsv, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv, skills/workflow-health/scripts/mail.py, dev/local, docs/wiki/How-to-use-Monitoring.md
- ETA: 500 active minutes (estimate 399m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. The hourly email reproduces the example's structure in full: - every section, in the example's order, under its emoji heading (🔥 CRITICAL PATH, ⚠️ NEEDS YOU, 🔗 WHAT BLOCKS WHAT, 📋 TASKS, 🎯 GOALS, ✅ MERGED TODAY, ❓ UNKNOWN RIGHT NOW, plus any other section the example has); - each table with the example's columns in the example's order (for example NEEDS YOU: 🔥, Decision, Repo, Blocks, Waiting; TASKS: 🔥, Task, What it is, Repo, Goals, Progress, Blocked by, Blocks, Status; GOALS: St, Goal — what it does, Repo, Machine · worker, Step, Progress, ETA, Blocked by; MERGED: PR, Goal — what it does, Repo); - the 🔥 ranking rule, the progress bars, and the marks (≈ for estimates, ❓ for unknown).
2. The page email reproduces the example's page format the same way (its field table: Goal, Task, Repo, Waiting, Blocks, Reminder; its options table; its marks), with a plain-text body and the same HTML attachment.
3. Each email's body is plain text: the example's sections, emoji headings and marks, readable on a phone, with any table too wide for a phone simplified to one line per row. The full HTML version, with real tables exactly as the example, is attached as an .html file.
4. Content comes only from the data the emails already gather. No new data source, recipient, timing or hold rule changes, and the private-name scan and hold run on both the body and the attached HTML file before sending.
5. A structure file in the repo lists only the section headings, table columns and marks (no example content). A red-first toy renders fixture data into the body and the attachment and checks every heading, column and mark against that file, in order. A local check, not in CI, also compares the structure file against the private example copy and fails on any difference. The PR notes list only the structure changes made, never the example's content.
6. BOARD-4 in docs/wiki/spec-BOARD.md is replaced by the new wording below, byte for byte, with its spec_data.tsv hash row, on your approval record.
7. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
