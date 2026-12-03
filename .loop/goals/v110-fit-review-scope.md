# Only what was asked

- Slug: v110-fit-review-scope
- Review: one
- Task: 1
- Touches: skills/workflow-delivery/references/commands.md, skills/workflow-delivery/scripts/flow_steps.py, dev/toy/test-review-scope.py, .loop/regression.tsv, skills/workflow-delivery/scripts/goal_steps.py, .loop/regression-relevel.tsv, .loop/kept/v110-fit-review-scope.tsv, docs/wiki/How-to-use-Autonomous-sizing.md, docs/wiki/How-to-use-Cheap-checks.md, docs/wiki/How-to-use-Checks-by-size.md, docs/wiki/How-to-use-Deliver-first.md, docs/wiki/How-to-use-Delivery.md, docs/wiki/How-to-use-Fast-checks.md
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

## PR notes

- Done lines 2 and 3 are proved by wording and wiring only; no toy runs a real model's review of a diff. That is a gap for the FIT-5 gap reading, and it is not delivered.
- The plan's residuals R-01 to R-22 are in the file v110-fit-review-scope.plan-residuals.txt in the loop's runs folder.
- Known reds, the same on main: test-statuses.sh 3, test-cover.sh 38 and test-cover-lane.sh 33 FAIL lines. The qa lane's one known row is guards-resume (#4104).
- The IDEA record is local only. For a goal that is not one-review, an IDEA line is logged by reason and hash only, so done line 4 is unmet there (follow-up v110-fit-review-scope-other-4).
- The merge of main 54e698d14 into this branch is a pure union: 4 lines added and none removed in each of the two test-limit files.
