# Task 27 goal 1 (read-only): one page lists every owner and operation standing rule with the requirement that covers it, or where a new one would go, or temporary: retire

- Slug: rules-inventory-2
- Review: one
- Touches: docs/wiki, .loop, dev/toy, .loop/regression.tsv
- ETA: 445 active minutes (estimate 353m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. A page in the repo lists every rule in the three sources above, one row each, with its source, words, the requirement that covers it (page and ID) or the page a new one would go on or "temporary: retire", and whether a check enforces it today.
2. No rule's text is changed, and no private name, address or path appears; the private-name check passes on the page.
3. The page names each rule by its source label only for the console's private records (never copying the records file).
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

B2 (plan red team, enforced not asked) is fixed in the build: dev/toy/check-rules-inventory.py checks the page against the spec pages (cited ids exist, four fields per row, no duplicate id, no path, date, record number or session id) and plants each fault first; regression row rules-inventory-page-checks runs it. The private-name scan stays with private.py. B7 (rebuild from outside inputs) was accepted by the owner; a generator is a later carry.

Two things stated plainly: (1) the page's label sequence, the memory-index counts and the skipped-entries table are the inventory the done lines require, accepted as inherent by operation; (2) the goal and plan files are in every goal's pull request by the tool's design and are frozen (no history rewrite), accepted. The console may want to look at (1) before merge.
