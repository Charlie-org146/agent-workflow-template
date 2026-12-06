# Template v1.2.0 goal G4-2 (from #6077 "How we build in code", with #6032 where it bears): two owner rules become code that refuses the slip: "search and adopt first" (rule 5), "say how much was read" (rule 4).

- Slug: v120-how-we-build-1-2
- Review: one
- Touches: skills/workflow-delivery/scripts/goal.py, skills/workflow-delivery/scripts/guards.py, skills/workflow-delivery/scripts/reads.py, skills/workflow-delivery/scripts/fit.py, skills/workflow-delivery/references/commands.md, dev/toy/test-review-reads.py, dev/toy/test-how-we-build-1.py, .loop/regression.tsv
- ETA: 265 active minutes (estimate 209m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a goal brief that builds a tool (a new script, command or check) and has no "Searched" line naming at least one online solution and the one adopted, or building our own with a stated reason, when the goal is frozen or its plan is accepted, then the tool refuses with SEARCH_ADOPT_MISSING; a brief with the line passes, and a brief that builds no tool is not asked.
2. Given a reviewer's reply ends with `READ: <40-hex head> full`, when the reply is recorded, then the mark is the reader's `READ-COUNT: <n> of <m>` line; the tool refuses with READ_COUNT_MISMATCH when there is no such line, when n is not equal to m, or when m is not equal to the line count of `git diff <base>..<head>` at the named head (the text the reader is given), and the mark is not kept as full; a line whose two numbers match that count is accepted.
3. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
