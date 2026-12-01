# a PENDING that leaves the decision to the owner is never approved automatically

- Slug: owner-pending-never-auto-2
- Review: one
- Touches: skills/workflow-delivery/scripts/dlf.py, skills/workflow-delivery/scripts/outcomes.py, dev/toy/test-owner-pending-never-auto.py, .loop/regression.tsv, .loop/regression-relevel.tsv, skills/workflow-delivery/scripts/owner_gate.py
- ETA: 305 active minutes (estimate 241m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a step ends with a PENDING whose text names the owner as the one who decides (for example "the owner decides", "owner's call", "needs the owner"), then neither the deliver-first choices, one_review nor auto-approve approves it; the step stays held and the PENDING goes to the owner's queue. A toy using a live owner-question review text (generic form) shows it, red first on today's code.
2. Given a PENDING the classifier cannot place, then it is held as well, not taken as "other".
3. Every other PENDING behaves as today; a toy shows a plain "continue" PENDING still taken where it is today.
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
