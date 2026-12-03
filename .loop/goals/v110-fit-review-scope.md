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

- Done lines 2 and 3 are met by the toy dev/toy/test-review-scope.py, which prints ALL PASS (13 lines); the rows review-scope-opener, review-scope-unrequested, review-scope-nongoal and review-scope-idea-record were seen red and then green, and a clean copy of main printed 12 FAIL lines from the toy at a6b7a4224. The toy proves the review routine's wording and wiring, not a real model's review of a diff; the FIT-5 measured reading is a later check.
- The plan's residuals R-01 to R-22 are in the file v110-fit-review-scope.plan-residuals.txt in the loop's runs folder.
- Known reds, the same on main: test-statuses.sh 3, test-cover.sh 38 and test-cover-lane.sh 33 FAIL lines. The qa lane's one known row is guards-resume (#4104).
- Line 4 holds for one-review goals; for other goals an idea is logged by reason and hash only; follow-up v110-fit-review-scope-other-5.
- The merge of main 54e698d14 into this branch is a pure union: 4 lines added and none removed in each of the two test-limit files.
- For this goal a reader's full read means every changed line of the diff, plus new and small changed files whole, with the unchanged remainder of large files read as hunks plus context. The tool defines no scope; the reader's own word is recorded.
- The reads at this head, in the readers' own words: plan-review A full, plan-review B partial, plan-review C full, the red-team partial, the review full. All five passed with no blocker.
- The red-team and review marked full at 16:44Z and 16:45Z on 3 December did not read the toy source, the kept record or the goal-file diff, so those two full marks were false. They were replaced by the reads above, made from 17:19Z.
