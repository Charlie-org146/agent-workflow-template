# the hourly flood cap counts only delivered pages, and the oldest held page goes first

- Slug: flood-count-fix
- Review: one
- Touches: skills/workflow-monitoring/scripts/page.py, dev/toy, .loop/regression.tsv
- ETA: 540 active minutes (estimate 429m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. An undelivered attempt doesn't count toward the per-hour cap, and the cap value is unchanged.
2. Once the cap frees, the oldest held page is sent first.
3. A toy shows both, red first on today's page.py.
4. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
