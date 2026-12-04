# lanes-trace-nightly checks the planned rows, not the branch diff, so it passes on main (#6042)

- Slug: v110-red-lanes-trace-nightly-2
- Review: one
- Touches: dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv, .loop/regression-relevel.tsv
- ETA: 285 active minutes (estimate 226m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given any working copy of the repo, main included (HEAD equal to origin/main), when dev/toy/test-lanes-trace-nightly.py runs, then its pr and nightly cases read the level's planned rows (planned(LEVEL, None)[0]), not the diff-based todo. Every assertion, the 100-row floor and the lanes-trace-check check stay as they are.
2. A new land row, category defect, link https://github.com/Charlie-org146/agent-workflow-template/issues/6042, runs the toy in a throwaway clone of HEAD (its own .git; no ref in the shared repo moves) whose origin/main is HEAD, and requires both the toy's exit status 0 and its ALL PASS line. It is seen red on GitHub at a head that has the row and not the fix, and green at the fix head.
3. GitHub's checks pass at the fix head. After merge, row lanes-trace-nightly in main's first regression.yml push run is green; if it is not, #6042 is reopened. Existing tests and rows stay as they are apart from the toy's selection change named above.

## In this goal
- The toy's diff-free selection, the new defect row and its levels line.

## Not in this goal
- Any other change to tests, rows or known reds. Every assertion, the 100-row floor and the lanes-trace-check check stay as written, and a small selection still fails rather than being skipped.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
