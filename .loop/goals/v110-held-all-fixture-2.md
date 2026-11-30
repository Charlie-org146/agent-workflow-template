# held-all's toy builds the workflow-setup branch it merges, so held-all passes on main (owner C740, line 2 reworded by C758)

- Slug: v110-held-all-fixture-2
- Review: one
- Touches: dev/toy/test-board-held.sh, .loop/regression.tsv
- ETA: 265 active minutes (estimate 210m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given dev/toy/test-board-held.sh on main, when it runs, then its setup makes the workflow-setup branch that lines 24-25 merge, and the held-all row passes; a toy check shows the fixture break red on today's code (8cf65b35b) first.
2. Only the fixture setup and the one stale grep at test-board-held.sh:380 change (to graph.ready's current text, still checking 'slots full (1 of 1)'); no check is removed or weakened
3. Given the package, when the goal's checks run, then every script stays under 20,480 bytes, no test is loosened, no row turns red, and committed text never names the service repo.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- Owner C740 started the goal; C758 reworded done line 2; C761 approved the two edits to dev/toy/test-board-held.sh exactly as sent.
- The held-all toy's isolated HOME had no private-name list, so setup.py --bare refused and made no workflow-setup branch; the fixture now creates an empty list (9 FAILED on bd34f676d, none after). The one stale grep at :380 takes graph.ready's current text and still checks 'slots full (1 of 1)'. No check is removed or weakened.
- The held-all row's seen_red is recorded by a break that restores the old :380 grep; a break that only deletes the fixture line stays green in the row's own run, because regression.py red sets LOOP_PRIVATE_NAMES=/dev/null.
- Toy runs were in isolated clones with their own .git and HOME.
- Findings 4 (.loop/regression.tsv, the held-all seen_red date) and 6 (dev/toy/test-board-held.sh, the C761 edits) closed not-taken with console C763. held-all's CI red was the stale :380 grep; the private-names fixture line matters for plain toy runs (row runs get LOOP_PRIVATE_NAMES).
- dev/toy/approved-row-changes.tsv: one line for held-all's seen_red date (console C791).
