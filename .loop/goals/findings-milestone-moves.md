# Move every LATER finding and open v1.1.0 issue to the v1.2.0 list by name, so v1.1.0 has none open

- Slug: findings-milestone-moves
- Review: one
- Task: 29
- Touches: docs/findings-milestone-moves-2026-12-01.md, docs/findings-count-2026-12-01.md, docs/v110-open-issues-batch-2026-12-01.md
- ETA: 400 active minutes (estimate 318m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Each finding or issue marked "later" is moved to the v1.2.0 milestone by name, with its one-line reason, and each v1.1.0 milestone issue left open after findings-rulings is moved the same way or closed with its fix named.
2. When the goal is done, the v1.1.0 milestone has no open issue and no v1.1.0 goal record has an open finding. The count page is regenerated to show both are empty.
3. The goal changes no code and no test.
4. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

Template v1.1.0 · findings task · milestone-moves goal: the 20 LATER findings are named on the v1.2.0 list page and every open v1.1.0 issue is moved, closed on merge or named with its why (findings-milestone-moves, task 29).

Done line 2 (frozen) is read as the owner ruled it (o1284): "milestone-moves line 2: met when every open finding and every open v1.1.0 issue is named with its why". The list page (docs/findings-milestone-moves-2026-12-01.md) names the 20 LATER findings with their reasons (A14 and A17 marked "confirm, then fixed by #5965", A23 marked "test loosened: rule before v1.2.0", A5 left open), the 15 issues that move, the 8 that close on merge, the 8 held and 3 kept issues with their why, and every finding that stays open (A1 to A3, A5, A7, A8, and the PC's two) with its why. The count page (docs/findings-count-2026-12-01.md) is regenerated from the tool's finding reader and is NOT a tool record: it is a hand-scrubbed copy, as it states. The owner batch page (docs/v110-open-issues-batch-2026-12-01.md) carries the owner's ruling "as recommended" (o1283) on the 20 other open issues.

The moves, the list issue and the milestone are written by the operation session through the loop's tools (milestone.py, mailbox.py), dry run first, not by this branch. The closes ride this pull request body and take effect only when it merges to main. This branch changes docs only, no code and no test (done line 3). The package line (done line 4) is the full GitHub run's, on the head of the pull request.

Closes #5860 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282)
Closes #5863 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282)
Closes #5877 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282)
Closes #5881 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282)
Closes #5886 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282)
Closes #5887 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282)
Closes #5898 (fixed by #6025, o1283)
Closes #5876 (o807, o1283)
