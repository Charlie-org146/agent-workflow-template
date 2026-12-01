# The release step picks a next version that is never an existing tag (#5883)

- Slug: v110-release-free-tag
- Review: one
- Touches: skills/workflow-release/scripts/release.py, skills/workflow-release/scripts/autorelease.py, dev/toy/test-release-free-tag.sh
- ETA: 305 active minutes (estimate 244m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given tags up to v1.0.168 and `VERSION` 1.0.112, when the release step picks the next version, then it picks one after the newest of the two (the newest tag here), never an existing tag.
2. Given `VERSION` newer than every tag, then it picks the next version after `VERSION` (unchanged behaviour).
3. A toy shows the old code picking an existing tag (seen red) and the fixed code picking a free one.
4. Nothing is tagged, released or pushed by the toy, and `VERSION` on main is left as it is (correcting it is a release step, not this goal).
5. The package, docs and test checks pass, and no test is loosened.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
