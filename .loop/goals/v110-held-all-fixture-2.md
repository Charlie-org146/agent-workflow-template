# held-all's toy builds the workflow-setup branch it merges, so held-all passes on main (owner C740, line 2 reworded by C758)

- Slug: v110-held-all-fixture-2
- Review: one
- Touches: dev/toy/test-board-held.sh
- ETA: 265 active minutes (estimate 210m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given dev/toy/test-board-held.sh on main, when it runs, then its setup makes the workflow-setup branch that lines 24-25 merge, and the held-all row passes; a toy check shows the fixture break red on today's code (8cf65b35b) first.
2. Only the fixture setup and the one stale grep at test-board-held.sh:380 change (to graph.ready's current text, still checking 'slots full (1 of 1)'); no check is removed or weakened
3. Given the package, when the goal's checks run, then every script stays under 20,480 bytes, no test is loosened, no row turns red, and committed text never names the service repo.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
