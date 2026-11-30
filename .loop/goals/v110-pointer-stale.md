# docs.py check stops naming pointer pages STALE (owner R13, console C517 approving ASK 162; TD3033/TD3037): a pointer page holds only moved lines (spec.py SPEC_POINTER_SHAPE), so no truthful edit can clear it, and every goal touching mapped code hits it (deliver-first v110-console-package-other-5).

- Slug: v110-pointer-stale
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-docs/scripts/docs.py, dev/toy
- ETA: 300 active minutes (estimate 238m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a pointer page (one listed by spec.pointers) whose mapped paths have commits since the page, then docs.py check does not name it STALE, as docs.py already leaves pointer pages out of feature_pages.
2. Given a spec page that a pointer page points to, when its mapped paths have commits since that page, then docs.py check still names that spec page STALE.
3. A toy shows line 1 red on the old code first, then green, with line 2 holding in both.
4. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
