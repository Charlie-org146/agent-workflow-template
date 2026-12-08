# Template v1.2.0 goal (reshaped from v120-touches-commit by the owner's word on item 36; from #6077 "How we build in code"): the owner rule "commit the touches line" (rule 3) becomes a refusal at the pull request.

- Slug: v120-touches-pr-check
- Review: one
- Touches: skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-delivery/references/commands.md, dev/toy/test-touches-pr-check.py, .loop/regression.tsv
- ETA: 255 active minutes (estimate 201m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a goal whose recorded touches are not all carried by the Touches line of the goal file at the head `goal.py pr` would push (a missing Touches line or goal file counts as not carried), when `goal.py pr` runs, then it refuses with TOUCHES_UNCOMMITTED, naming the goal file and the fix, and pushes nothing; `goal.py touches` makes no commit.
2. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
1. Run the new toy dev/toy/test-touches-pr-check.py from a clean checkout.
   Expect: it prints one PASS line per case and exits 0.
