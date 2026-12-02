# Only what was asked

- Slug: v110-fit-review-scope
- Review: one
- Task: 1
- Touches: skills/workflow-delivery/references/commands.md, skills/workflow-delivery/scripts/flow_steps.py, dev/toy/test-review-scope.py, .loop/regression.tsv, skills/workflow-delivery/scripts/goal_steps.py
- ETA: 395 active minutes (estimate 315m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. The reviewer asks of every diff: does it do anything the done lines don't ask for, or anything the goal's "Not in this goal" list or a touched feature's Non-goal rules out? A yes fails the review, with the line it breaks named.
2. A goal whose diff adds one behaviour its done lines don't ask for fails review. A toy is seen red on main, then green.
3. A diff doing what a touched feature's Non-goal rules out fails review. A toy shows it.
4. The extra idea from that review is filed as a decision record, never code in that goal. A toy shows it.
5. The docs and test checks pass, and no test is loosened.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
