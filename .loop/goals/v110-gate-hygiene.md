# Task 21 goal 2c (split approved under owner item 142; owner 'parallel them as much as possible'): the review and merge-gate rows of the task 21 goal 2 carry list (sha256 b06d4f66...dea134), and only those.

- Slug: v110-gate-hygiene
- Review: one
- Touches: .loop/regression.tsv
- ETA: 545 active minutes (estimate 436m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a merge whose CHECK line names a review (such as plan-review full 3), when that review's last read did not read the full diff at the head being merged, then the check line is refused and merge refuses, naming the review and the head it read.
2. Given commits after a goal's last review, then pr and merge refuse until a review reads the new head; and task 20's f7b10631a, 322daff3e and df0c1af05 and task 3's 53609b2ed each get a review read, with every finding fixed or named in the PR notes as a later goal.
3. Given a batch on the machines.py batch path that holds a goal with no cover claim, then the local check runs for that goal, as it does outside a batch.
4. Given a goal that is paused, then its run file stops reading running at the pause itself, not only at the next tool write.
5. Given an idea record whose items are PENDING, then it prints PENDING and never AUTO-APPROVED.
6. Given an owner-approved not-taken for a pr-diff tests finding, then a close path exists for it and the goal can reach its pull request.
7. Given two goals that use the lane for the first time at the same time, then they never take the same lane slot (issue 5957).
8. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
