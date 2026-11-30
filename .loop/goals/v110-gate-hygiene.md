# Task 21 goal 2c (split approved under owner item 142; owner 'parallel them as much as possible'): the review and merge-gate rows of the task 21 goal 2 carry list (sha256 b06d4f66...dea134), and only those.

- Slug: v110-gate-hygiene
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-release, skills/workflow-delivery, skills/workflow-monitoring/scripts/machines.py, dev/toy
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
1. Run `python3 dev/toy/test-merge-batch.py` in an isolated clone. Expect: PASS lines "a batch member with no run record and no cover claim merges alone, held by the local check" (line 3, met by reproduction; no code changed) and no FAIL.
2. Run `bash dev/toy/test-lane-control.sh` in an isolated clone. Expect: ALL PASS and the line "20 first-use waiters on an empty pool, three rounds: no crash in the queue sweep, every one finishes, and no two hold the one slot at once" (line 7; the race is a sweep crash that lets a lane run without a slot, a different race from the toy timing in issue 5957's "collide" text).
3. Run `python3 dev/toy/test-who-merges.py` in an isolated clone. Expect: the PASS line "a held goal reads PAUSED since <time>; one that is not held reads nothing" (line 4 is UNMET as written: the status field is unchanged; a later goal owns "a paused status value every reader handles"). One FAIL in that file, "only worker.py ... starts merge.py", is on main as well (mailbox.py) and is not from this goal.
4. Line 5 is UNMET (dev/toy/test-goal.sh:166 holds deliver-first behaviour); a later goal is named in the PR notes.
5. Lines 1, 2 and 6 are built in Phase B (after task 19 merges): Expect REVIEW_UNREAD, REVIEW_NOT_FULL, REVIEW_STALE, READ_LINE and OWNER_RECORD_BAD refusals with the texts in references/commands.md.

