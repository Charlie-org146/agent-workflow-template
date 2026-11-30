# A path-matched test safety class can close as fixed when ruled (owner item 176, rec R via TD3084; re-frozen per TD3090 to accept console records; deliver-first v110-board-note-other-1): today finding-close refuses a fix for a class that matches by path, so a ruled test change has no close path.

- Slug: v110-ruled-test-close-2
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-delivery/scripts, dev/toy
- ETA: 390 active minutes (estimate 312m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a finding whose class is a test loosened or deleted, matched by its path, when goal.py finding-close --how fix names an approving record id (a console Cnnn record or an owner oNNNN record) that names this goal and the file, and a fresh reader's reply ending VERDICT: FIXED, then it closes as fix and records the record id.
2. Given the same finding with no record id, or an id not in the ledger, or a reader reply that does not end VERDICT: FIXED, then the close is refused and says which part is missing.
3. Given any other path-matched safety class, then nothing changes: it still closes only by drop or stop.
4. A toy shows lines 1 to 3, red first on the old code.
5. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
