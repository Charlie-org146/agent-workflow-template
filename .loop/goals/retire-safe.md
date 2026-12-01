# goals stop waiting on most safety classes; only money, unrecoverable deletes and loosened or deleted tests still wait for your word

- Slug: retire-safe
- Review: one
- Touches: docs/wiki, skills/workflow-delivery, .loop/spec_data.tsv, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv, skills/workflow-docs/scripts/spec_data.tsv, README.md
- ETA: 580 active minutes (estimate 461m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. spec-SAFE.md is rewritten to keep only these: SAFE-1's list becomes "money, and deleting what can't be restored"; SAFE-2 (a goal meeting one of them stops and waits for your own word, never a relayed message) stays; SAFE-3 stays for that list. The other classes leave the list: security and sandbox settings, private data, steward merges, and a change to what a feature promises. The page's text changes are this wording, byte for byte, with its hash row.
2. safety_scan.py no longer adds start-review items, findings or closes for the classes that left. It still does for money and unrecoverable deletes, and still raises "a test loosened or deleted" findings as today, closed only by a record.
3. Regression rows that check only the classes that left are retired or rewritten, each named in the PR. Rows for money, unrecoverable deletes and the loosened-test rule are kept unchanged. No other row is loosened. A toy shows, red first: a security-settings item no longer stops a start, a money item still does, and a loosened test still opens a finding.
4. SCAN, GUARD and ACCS are untouched. The private-name scan, the hooks, the rulesets and least access all still run, and a toy shows a private name is still refused.
5. It starts only after owner-pending-never-auto-2, plan-ahead-owner-2 (merged) and #6011 have merged.
6. The package and suite line.

## PR notes

- SECRET-in-diff: the diff scan no longer raises a class for a secret-shaped added line (owner answered "Drop"). A private name or key-shaped value is still withheld ("text withheld") and never printed or filed raw. On a one-review goal such a stop continues with no finding (withheld, goal continues); on the other path it still waits.
- Rows: none retired, none rewritten. No regression row checked only a retired class; the mixed rows (699, 701, 704, 762-766) are kept unchanged. One row added: retire-safe-classes (with its relevel line).
- Removed or inverted toy assertions (only the retired classes): the security, private-data and steward cases in test-dlf-stops, test-dlf-wire, test-dlf-mutations, test-one-review-decide, test-one-review-findings and test-one-review-start now assert "no longer a class" or were removed, each marked retire-safe; test-one-review-start swapped its security item for money. ga1b flips from False to True (plan H7). No kept-class assertion was weakened.
- unapproved() still blocks a changed Reviewed requirement: asserted by test-one-review-start.py lines 628, 637, 662 and 669, rows orv-start-review and orv-checks-stay.
- test-one-review-decide "every Reviewed requirement of a real page is read (0 of 0)" fails the same on main 0dd364d20 (dlf retire-safe-other-1), not from this goal.
- ga1 passed on a crash (safety_named holds on any exception): it came in with 9914e0eb3 (owner-pending-never-auto-2), before this goal; fixed here by 861eed34f (console C1175).
- A changed Reviewed unit raises the page-review class again (PROMISE is not retired or aliased); a retired class name in a record is read as "other". An old task page that still lists a retired class is asked again as "unlisted" (review finding).
- docs/wiki/spec-SAFE.md: besides the SAFE-1 wording, the SAFE-2 Tests row was rewritten (security setting becomes spend money; plan F5), beyond the frozen wording, with its hash row.
- safety class check: diff_classes names "deleting what cannot be restored" on dlf.py's ALL_WORDS (the detector word list moved); owner o1287: "Not a deletion". The "a test loosened or deleted" hits are the six approved toys (C1149, C1169, C1175).
- Lows left open from the reviews: a toy with the real goal.py answer instead of a fake guards.cmd_answer, a non-string class TypeError, stale ACTS entries (SECURITY, STEWARD) in safety_scan, outcomes.py has 61 bytes left under the 20,480 limit, toy cases for a retired class through start_answer.checked and outcomes.cmd_decide.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
