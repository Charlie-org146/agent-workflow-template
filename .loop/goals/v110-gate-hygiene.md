# Task 21 goal 2c (split approved under owner item 142; owner 'parallel them as much as possible'): the review and merge-gate rows of the task 21 goal 2 carry list (sha256 b06d4f66...dea134), and only those.

- Slug: v110-gate-hygiene
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-release, skills/workflow-delivery, skills/workflow-monitoring/scripts/machines.py, dev/toy, skills/workflow-regression/scripts/slots.py, skills/workflow-monitoring/scripts/pause_view.py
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


## PR notes

- Done lines 4 and 5 are UNMET. Line 4 (a paused goal's run file stops reading running): only a derived view was built (pause_view.py prints "PAUSED <slug> since <time>" from sessions.py report --hold); the status field is unchanged because no status value is safe for every reader today (waiting reads as "Your move"). Later goal: "a paused status value every reader handles". Line 5 (an idea record with PENDING prints PENDING, never AUTO-APPROVED): not built, because dev/toy/test-goal.sh:166 holds the deliver-first (DLF-1.1) behaviour that a PENDING decision is auto-approved. Later goal: "the DLF-1.1 PENDING assertion". Both go to the owner as one R15 ask.
- Done line 3 was already met on main (the local check runs inside a batch); the toy and the row gate-batch-local-check keep it, with no code change.
- Done line 7: the race fixed is a sweep and release race in slots._first that let a lane run without a slot; it is a different race from the toy timing in issue 5957's "collide" text. Its row gate-slot-sweep is red on the old code only probabilistically.
- Done lines 1 and 2 are met as "a recorded read at the right head": the READ line is the reviewer's own word ("full" is self-declared), and goals started before this change carry no reads_from, so they get no new protection. Line 2's four old commits need review reads in a later run. The one new helper file is skills/workflow-delivery/scripts/reads.py (operation-mac OK, TD3236). reads.BOOK does not list the goal files: a read goes stale on any change to a goal file except the tool's own touches commit, found commit by commit (the message is exactly "Goal: <slug> touches" and the diff changes only the Touches line); a PR-notes or Verify-by-hand edit stales a read (TD3245).
- Item 6 reuses the --record console path of v110-ruled-test-close-2: finding-close --how not-taken --record Cnnn. It ADDS a close path to the "a test loosened or deleted" gate, so this PR's merge is the OWNER's (as with #6003). o-records stay refused (owner item 194).
- ruled.py is also in the Touches of the frozen goal v110-ruled-test-close-o-record: whichever builds second merges the other first. hand_note moved whole from outcomes.py into ruled.py (outcomes.py was within 191 bytes of its cap).
- Script sizes by the tool's own check (dev/package.py MAX_SCRIPT = 20 * 1024 = 20,480; a script fails at or over it): outcomes.py 20,240, slots.py 20,378, sessions.py 19,580, merge.py 15,589, start_review.py 15,180, fit.py 14,888, goal.py 14,058, goal_steps.py 11,336, flow_steps.py 7,903, ruled.py 5,132, reads.py 4,597, pause_view.py 1,038. package --static: PASS, 163 files.
- Pre-existing, not from this goal, for later goals: the test-who-merges.py FAIL ("only worker.py ... ['mailbox.py', 'worker.py']") on 0d4cb7bf1; three flaky lane-control checks on 0d4cb7bf1 (a SIGKILLed holder frees its slot; three full lanes with 2 lane slots; a hand run off a terminal stops waiting after 4x the time limit); the SIGKILL check failed in 1 of 3 full runs of both the base and this branch.
- Plan record: red team 2 recorded reads, plus 2 fresh reads after the owner's accepts (principles 1, 2, 8 accepted, o1224); the 3 plan-review reads in plan.txt covered earlier plan versions, and 3 fresh plan-review reads on plan sha 451a48a8fdd7 are pasted in the run notes.
- slots.py is near its limit: +168 bytes in this goal, 20,378 of 20,480 (102 under). outcomes.py 20,390 of 20,480 (90 under); reads.py is 5,868 bytes, the one new helper file; ruled.py 5,221.
- Review fixes inside this goal: finding-close not-taken with a record now stays closed (its close entry carries the record id and is not reopened by its files), needs a token for EVERY file of the finding, and only for a finding of the tests class alone; reads.own() counts only the branch's own non-merge commits since the read (a clean merge of main into a file both sides changed does not stale a read); VERSION, CHANGELOG.md, .loop/START.md, CLAUDE.md and AGENTS.md are bookkeeping (the tool writes them at pr); merge.py refuses when reads.py cannot load; a reply that ends STEP: failed or pending is not refused for a missing READ line. Known limits: a `.plan.md` under .loop/goals/ never stales a read; the READ line is the reviewer's own word; the read check applies only to a recorded CHECK row naming plan-review or review.
- The files this PR changes differ from the plan's Files line (the plan is frozen at sha 451a48a8fdd7): not touched, though planned: lanekit.py, merge_steps.py, machines.py, test-review-evidence.py, test-review-hold.py, test-one-review-decide.py, test-one-review-findings.py; touched, though not listed: reads.py, ruled.py, pause_view.py, start_review.py, sessions.py, test-not-taken-pr-diff.py, test-review-reads.py, test-slot-sweep.py, test-who-merges.py (each named in the build reports to operation-mac). There is no row for line 2's four old commits (a later review run) or for line 5 (unmet).
- Known gaps in the toys: no case for a finding of two files with a token for one only, or of a mixed class (the code needs a token for every file and the tests class alone); no case for a STEP: failed reply without a READ line; no case for merge.py refusing when reads.py cannot load; reads.own() ignores what a merge commit resolved by hand; BOOK entries match by prefix.
- reads.tool_only (the tool's own VERSION bump and START.md regen commits) checks the exact commit message and the file set, not the content; the version file is hardcoded as VERSION. Two later delta reads (2f82fed4c with 6975b7e00; the tool_only base fix) found no other important findings; the last commits after the final read (faa3809fc: one toy) were not read by a voice.
- lane-limit-150 (its command is the toy check "three full lanes with 2 lane slots: one waits with LANE_WAIT naming the holders, all three pass" in dev/toy/test-lane-control.sh) is red on the base 0d4cb7bf1 too: it failed in 2 of 3 full runs of the unchanged base there, and failed once and passed once alone at this goal's head. It is not caused by this goal; a red row is not a pass, so the qa record says so and a ruling is sought.

