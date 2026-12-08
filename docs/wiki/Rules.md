<!-- workflow-docs -->
# Rules: every rule I set is tracked until a feature enforces it
Principle: 2 Sensed

Principle 2, Sensed · draft, not yet approved

### Problem

- A rule I set lives in a chat or a note, so I can't list my rules or see which are kept.
- I can't tell whether a rule is still done by hand, by a script or by a tool, or when that changed.

### Where it runs

| Where | What happens there |
|---|---|
| In the repo | .loop/rules.tsv holds one line per rule. |
| As a tool | `health.py status` prints one line per feature; with `--write` it also writes the table at the end of this page. |
| On the wiki | This page, with every rule's words, is published with the wiki. |

### Functional requirements

- **RULE-1** (New) Each rule is one line with an ID, my words, the date, its enforcement (hand, script or tool) and its home feature or "no feature yet". A line missing one of these, or a reused ID, fails the check and is named.
- **RULE-2** (New) The status check marks every rule and feature requirement met, not met or not checked, with its evidence. Only a passing test of its own makes an item met, and an item whose only test is older than its last change is not checked.
- **RULE-3** (New) A not met item carries a suggestion, and a not checked item names the check that would show it.
- **RULE-4** (New) A rule's line keeps every move of its enforcement or home with its date. A retired rule leaves the active list and stays on this page.
- **RULE-5** (New) A status check prints one line per feature naming only its not met items; run with `--write`, it writes the full table to this page.

### Non-functional requirements

- **RULE-6** (New, Sensed) Two `status --write` runs on one commit and one set of test records write the same page, within `1 minute`.

### Non-goals

- It doesn't run tests (Tests does).
- It doesn't change what `health.py check` reports.
- It doesn't fix what it finds, and it writes no rule for me.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| RULE-1 | Rule lines on main that fail the check. | 0 | No rules file. |
| RULE-2 | Items shown met without a newer passing test of their own. | 0 | Not measured yet. |
| RULE-3 | Not met or not checked items with an empty last column. | 0 | Not measured yet. |
| RULE-4 | Moves or retired rules missing from this page. | 0 | Not measured yet. |
| RULE-5 | Features with no line in a status check. | 0 | Not measured yet. |
| RULE-6 | Status checks over the time limit. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| RULE-1 | `rulebook-file`: a line with no date, and a second R1, each fail the check and are named. |
| RULE-2 | `rulebook-marks`: a pass recorded before the requirement's last edit shows as not checked. |
| RULE-3 | `rulebook-hints`: a failing item shows a suggestion; an untested one names where to add its row. |
| RULE-4 | `rulebook-moves`: a retired rule is gone from the active table and listed with its moves. |
| RULE-5 | `rulebook-output`: a feature with one failing and one untested item names only the failing one. |
| RULE-6 | `rulebook-same`: two runs give identical pages, each within the limit. |

### Settings

None.

### Reference

- adapted: [The feature layout](spec-FEAT.md) Same ten sections and one ID per requirement.
- own: the rule list and status table. No standard tool matches an owner's rules to this repo's test records.

### Revisions

- Draft 1, 2026-12-08: written in the plan of v130-rules-as-requirements.

## Status

<!-- rules:begin -->
<!-- rules:end -->
