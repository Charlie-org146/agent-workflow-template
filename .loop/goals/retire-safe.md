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

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
