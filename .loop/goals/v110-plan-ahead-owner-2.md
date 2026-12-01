# plan_ahead approves only with the owner's recorded answer, never an owner-class PENDING, when auto_approve is false (replaces v110-plan-ahead-owner, C861)

- Slug: v110-plan-ahead-owner-2
- Review: one
- Touches: skills/workflow-delivery/scripts/dlf.py, dev/toy/test-plan-ahead-owner.py, .loop/regression.tsv
- ETA: 425 active minutes (estimate 338m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given auto_approve false, when a step ends PENDING, then dlf.autoapprove (skills/workflow-delivery/scripts/dlf.py:325) with auto_approve false, plan_ahead approves only with the owner's recorded answer, and never a PENDING that is SAFETY or can't be classified; otherwise the step stays held.
2. Given a PENDING whose class is owner-only, then plan_ahead never approves it, whatever auto_approve says.
3. A toy shows the old path auto-approving with auto_approve false (red on main first), then refusing after the fix.
4. Only that path changes: no other approval rule is loosened, and the diff touches dlf.py, the toy, its row and its notes only.
5. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
