# The v1.1.0 release brief becomes revision 5, word for word as the owner approved it apart from its last line, which records the approval (C2271, C2306)

- Slug: v110-release-brief-r5-3
- Review: one
- Touches: docs/release-brief-1.1.0.md
- Searched: none needed; a text goal, no tool built.
- ETA: 240 active minutes (estimate 191m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. docs/release-brief-1.1.0.md equals the approved revision 5 (sha256 e310e55f339a85c9088b2b1b55fd82571350a2da9f2cfb0a50fcf0cae3e5ac23) with exactly one change: its last line reads "Revision 5, approved by the owner on 2026-12-03." It is checked on the branch before any push. No other file changes apart from this file and the goal's own files.
2. GitHub's checks pass at this goal's head, including every row whose toy reads docs, the wiki or PRD lines (#5278). The PR names any such row the affected-test choice leaves out.

## Verify by hand

1. Compare docs/release-brief-1.1.0.md at the PR head with the approved revision 5 (sha256 e310e55f339a85c9088b2b1b55fd82571350a2da9f2cfb0a50fcf0cae3e5ac23). Expect: docs/release-brief-1.1.0.md equals the approved revision 5 apart from its last line, which reads "Revision 5, approved by the owner on 2026-12-03."
2. Open docs/release-brief-v1.1.0.md at the PR head. Expect: docs/release-brief-v1.1.0.md is unchanged from main.

## PR notes

<!-- The plan's PR-notes step fills this before the push. -->

- Gap list (C2329): the PR body carries a "## Gap list" section before any merge ask. It lists every gap between the diff and the pages the change touches, or says "No gaps". A safety or privacy gap stops the merge and goes to operation-top at once.
