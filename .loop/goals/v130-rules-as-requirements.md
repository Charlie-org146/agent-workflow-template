# Every rule the owner sets is tracked like a feature requirement: one line with the owner's words, date, enforcement and home feature, shown in every status check as met, not met or not checked with evidence, and moved from hand to script to tool until a feature enforces it.

- Slug: v130-rules-as-requirements
- Review: one
- Touches: skills/workflow-health/scripts/rulebook.py, .loop/rules.tsv, skills/workflow-health/scripts/health.py, docs/wiki/Rules.md, docs/wiki/How-to-use-Health.md, dev/toy/test-rulebook.sh, .loop/regression.tsv
- ETA: 710 active minutes (estimate 567m plus a 25% margin)
- Searched: At 19f418f4. Adopted, not rebuilt: the feature layout and the requirement-and-test pairing of the Features page (FEAT-1, FEAT-2, FEAT-6: a Reviewed requirement with no passing test shows as not enforced); health.py's report and its existing rule set (skills/workflow-health/scripts/rules.py and .loop/health-rules.json, read before the plan to see what they already cover); the spec IDs in docs/wiki/spec-*.md (RULE is unused). New: rulebook.py (reads .loop/rules.tsv and the spec pages, joins each item to its test results, prints the per-feature line and writes the page table) and the Rules feature page. One writer per file: T1 (v130-local-test-fallback) owns board_status.py; this goal owns health.py; neither edits the other's.

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given the rules file, then each rule is one line with an ID, the owner's words, the date, its enforcement (hand, script or tool) and its home feature or "no feature yet"; a line missing any of these, or a reused ID, fails the check and is named.
2. Given the rules and the feature requirements, then the status check marks each one met, not met or not checked, with its evidence; an item is met only by a passing test of its own, and an item whose only test is older than its last change is not checked.
3. Given a not met item, then it carries a suggestion; given a not checked item, then it names the check that would show it.
4. Given a rule whose enforcement moves (hand to script, script to tool) or whose home feature now enforces it, then the line keeps each move with its date, and a retired rule leaves the active list but stays on the page.
5. Given a status check, then the chat output is one line per feature naming only its not met items, and the full table is written to the feature's page.
6. The new feature page Rules (spec ID RULE) holds these requirements in the feature layout, with its text approved by the owner before it merges.
7. Each done line has its own test row, seen failing on the unchanged code; and the standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
