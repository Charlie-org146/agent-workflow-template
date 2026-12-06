# Template v1.2.0 goal G1 (source #6073 "Delivered as written in code", also #6032 where it bears): at merge a fresh reader lists every gap between the delivered change and what was written, and a gap list is produced before the release cut.

- Slug: v120-merge-gap-fresh-reader-2
- Review: one
- Touches: skills/workflow-delivery/scripts/outcomes.py, skills/workflow-release/scripts/cutcheck.py, skills/workflow-release/scripts/release.py, skills/workflow-delivery/SKILL.md, dev/toy/test-merge-gap-reader.sh, .loop/regression.tsv, skills/workflow-release/scripts/merge.py, skills/workflow-release/scripts/merge_steps.py, skills/workflow-delivery/scripts/gaps.py
- ETA: 320 active minutes (estimate 256m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a pull request with no fresh-reader record for its head, then the merge gate refuses it; given a record whose head has a passing read-count check and any number of GAP lines, it passes, except a GAP line marked safety or privacy, which refuses the merge; its text is written neither to the branch's gap file nor to the pull request, only that one is held.
2. Given a fresh-reader record, then the merge gate accepts it only when goal v120-how-we-build-1's read-count check passed for that head; G1 adds no count check of its own. While that check is not on main, the gate records 'read-count: not present' on the record and judges the reader record without it; once it is on main, it is required.
3. Given a release with merged goals, then a gap list is printed before the cut and the cut is refused without it.
4. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
