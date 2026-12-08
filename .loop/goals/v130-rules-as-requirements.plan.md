<!-- /autoplan restore point: "<review tmp>/loop-v130-rules-as-requirements-autoplan-restore-20261208-125248.md" -->
## Implementation plan
# Plan: owner rules tracked like feature requirements (v130-rules-as-requirements)

Base 19f418f4. Goal file: .loop/goals/v130-rules-as-requirements.md (7 frozen done lines). Design: .loop/goals/v130-rules-as-requirements.design.md.

Files: skills/workflow-health/scripts/rulebook.py, skills/workflow-health/scripts/health.py, .loop/rules.tsv, docs/wiki/Rules.md, docs/wiki/How-to-use-Health.md, dev/toy/test-rulebook.sh, .loop/regression.tsv, skills/workflow-docs/scripts/pageformat.py, docs/wiki/Tests.md, docs/wiki/Viewer.md, docs/wiki/Viewer.html, skills/workflow-docs/scripts/docs.py, .loop/regression-relevel.tsv
Lines: 700
Gates: docs check generated-page list
Classes: none

## Console answers this plan follows

1. Beyond the frozen Touches, only the files named below with their reasons, allowed by console allow 2026-12-08 13:23.
2. The Rules page text is a draft in this plan; the owner approves it before merge.
3. .loop/rules.tsv ships its header row only.
4. .loop/health-rules.json is not changed.

## What exists, and what is adopted

| Existing | Covers today | Use here |
|---|---|---|
| skills/workflow-health/scripts/rules.py | Fixed read-only health rules (freshness, tests, adoption, security, performance, hygiene, principle map); `last_runs()` reads each row's last status and date | Adopt its file and column order. rulebook.py reads status, date and commit from the same line of a row's record, never from two reads |
| .loop/health-rules.json | The repo's own command rules for `health.py check`; holds none today | Not changed. It gives an exit code only, so it cannot hold words, home or history |
| enforce.py | A requirement with no test row warns or fails in `check` | Unchanged; `check` stays as it is |
| defects.py | `table()` reads .loop/regression.tsv, `wiki()` finds the page folder | Adopt both |
| workflow-docs spec.py | `REQ` matches a spec requirement line; `SECTIONS` is the 10 feature sections (FEAT-1) | Adopt both |

There is no second rule checker: rulebook.py never runs a rule or a test. It reads the rule list and the recorded results.

## Files beyond the frozen Touches

| File | Reason |
|---|---|
| skills/workflow-docs/scripts/pageformat.py | One entry, `"Rules"`, in `GENERATED`. Without it docs.py reports docs/wiki/Rules.md as UNMAPPED and the pull request's docs check fails. |
| docs/wiki/Tests.md, docs/wiki/Viewer.md, docs/wiki/Viewer.html | Generated pages. Regenerated only if the docs check reports them stale after the new rows are added; otherwise untouched. Only by the docs tool, never by hand; this is not Viewer work, which stays stopped. |
| skills/workflow-docs/scripts/docs.py | The one check that applies the `"Rules"` entry only to a page carrying the rules marker line (below). Nothing else in it changes. |
| .loop/regression-relevel.tsv | The test levels of the new rows. T1 and T2 never write it at once; T2 merges first and T1 merges main in afterwards. |

Read from the code, not run. Rejected: a .loop/docs.tsv row (the page would then be held to the old page format and fail it, unless marked as a guide page, which may hold no requirement); a spec_data.tsv row for Rules.md (viewer.py requires every registered ID to sit on a spec-*.md page).

## Approach

### A Rules page in another repo

The `"Rules"` entry applies only to a Rules.md that carries the rules marker line `<!-- rules:begin -->`. pageformat.py holds the entry and adds it to `GENERATED` only for such a page; it knows no repo root, so docs.py makes that one check once it does, and counting.py, render.py and deployments.py read the same set in that process. Another repo's own Rules.md without the line, and its wiki publishing, are left exactly as today. Row rulebook-adopter.

### Rules file, .loop/rules.tsv

Header row, then one rule per line, tab separated: `id, words, date, enforcement, home, moves, retired, test`. `test` is empty, or the .loop/regression.tsv row IDs that are this rule's own tests, joined by `, `.

- `id`: `R` and a number with no leading zero (R1); anything else fails. Spec IDs have two letters or more, so they cannot collide.
- `enforcement`: `hand`, `script` or `tool`. `home`: a spec prefix that has a page (HLTH, RULE) or `no feature yet`.
- `moves`: empty, or `DATE enforcement OLD>NEW` and `DATE home OLD>NEW` entries joined by `; `.
- `retired`: empty, or `DATE`, or `DATE enforced by ID` when the home feature now enforces it. That ID must be a requirement on the rule's home feature page, or the line fails.

The check names the line number and the reason for: a wrong column count; an empty required field; a bad date, enforcement or home; words holding `<!--`; a repeated ID; a move whose OLD is not the previous NEW, or a last NEW that differs from the line's value; words holding a home folder path or an email address (the page is published); a `test` row that .loop/regression.tsv does not hold, or that another item already owns through any of the three links below (another rule's `test` column, a Rules page Tests cell, or a goal column holding a requirement ID). It also compares the file with every committed version on the base branch's first-parent history up to the merge base (on the base branch itself, up to HEAD), and fails: an ID that is gone; changed words or date under an old ID; a move or retirement dropped; an enforcement or home that differs from an earlier version with no later dated move leading to the current value. So a dropped move committed straight to the base branch still fails. With no earlier version, or a shallow clone, it says the history was not compared.

### Items and marks

Items are every requirement line on docs/wiki/spec-*.md and docs/wiki/Rules.md, and every rule that is not retired. An item's own tests: for a spec page requirement, the .loop/regression.tsv rows whose goal column is exactly its ID; for a rule, the rows its `test` column names; for a RULE requirement, the rows named in backticks at the start of its cell in the page's Tests table. A row whose goal is `R1` or `RULE-1` would turn the docs check red (criteria.py links only IDs registered in spec_data.tsv), so neither rules nor RULE requirements use the goal column. A row under an older ID that maps to the item is not its own; the evidence column names it.

| Mark | When | Last column |
|---|---|---|
| not met | any own row's last result is FAIL and is newer than the item's last change. This wins over any PASS | suggestion: run that row, read its failure, fix the code or the row |
| met | not not met, and an own row's last result is PASS and is newer than the item's last change | empty |
| not checked | every other case: no own row; never run; skipped; every result older than the item's last change; the line uncommitted; a source unread | the next step for that reason, below |

Last column of a not checked item, by reason: no own row, where to name one (a goal column of the ID for a spec requirement; the rule's `test` column; the Rules page Tests cell); never run, skipped or older, the row to run; uncommitted line, commit the line; unread run record, regression table or page, repair the named file; a result with no commit that is too close in date, run the row so a commit is recorded, or on a later day.

An item's last change is the newest commit that wrote any line of its block (`git blame` over the requirement line and its indented continuation lines, or over the rule's one line). A result with a recorded commit is newer when that commit contains the change. A result with only a date is newer when that date is at least two days after the change's UTC commit date, since the record's time zone is not known. A deliberate `regression.py red --break` run is never read as a result. A missing or unreadable source never gives met.

### `health.py status`

1. Check the rules file. On failure print each named line, write nothing, exit 1. A repo with no .loop/rules.tsv has no rules: say so in one line and go on with the requirements. With no rules and no requirements, print `nothing to check`, write nothing, exit 0.
2. Print one line per feature, in prefix order, then `no feature yet`: `HLTH: not met HLTH-2, HLTH-4 (3 not checked)` or `HLTH: not met none (5 not checked)`. Only not met items are named; the count names none and keeps an unchecked feature from reading as clean.
3. Replace the block between `<!-- rules:begin -->` and `<!-- rules:end -->` in docs/wiki/Rules.md with the full table, columns `item, feature, words, date, enforcement, moves, mark, evidence, suggestion or check` (words, date, enforcement and moves are filled for rules only), and a second table of retired rules, columns `item, words, date, retired, moves`. Evidence is `row STATUS date commit` for each own row, joined by `; `. A `|` in a cell is written `\|`. A missing page, or missing or doubled markers: the feature lines still print, nothing is written, one line names the page path and the lines to add (`<!-- workflow-docs -->` first, then the two rules markers), exit 1. The write is atomic and holds no run time, so the same inputs give the same bytes.
4. Exit 0 when the status ran, whatever the marks.

`health.py check` does not change and stays read-only. health.py gains the `status` parser and one usage line, about 300 bytes of its 1,488 bytes of room. rulebook.py stays under 20,480 bytes and runs `--help` alone (sibling imports are inside functions).

### Draft page text, docs/wiki/Rules.md (owner approves before merge)

```markdown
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
| As a tool | `health.py status` prints one line per feature and writes the table at the end of this page. |
| On the wiki | This page, with every rule's words, is published with the wiki. |

### Functional requirements

- **RULE-1** (New) Each rule is one line with an ID, my words, the date, its enforcement (hand, script or tool) and its home feature or "no feature yet". A line missing one of these, or a reused ID, fails the check and is named.
- **RULE-2** (New) The status check marks every rule and feature requirement met, not met or not checked, with its evidence. Only a passing test of its own makes an item met, and an item whose only test is older than its last change is not checked.
- **RULE-3** (New) A not met item carries a suggestion, and a not checked item names the check that would show it.
- **RULE-4** (New) A rule's line keeps every move of its enforcement or home with its date. A retired rule leaves the active list and stays on this page.
- **RULE-5** (New) A status check prints one line per feature naming only its not met items, and writes the full table to this page.

### Non-functional requirements

- **RULE-6** (New, Sensed) Two status checks on one commit and one set of test records write the same page, within `1 minute`.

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
```

## Build steps

1. dev/toy/test-rulebook.sh with the 9 cases below, each on a throwaway git repo with HOME set to a new empty folder. All fail.
2. rulebook.py: read and check the rules file; then items and marks; then the output and page write.
3. health.py `status`; .loop/rules.tsv header; docs/wiki/Rules.md; the `status` row in How-to-use-Health.md, which also says every rule's words are published with the wiki; the pageformat.py entry and the one docs.py check that applies it.
4. Add the 9 rows and their levels in .loop/regression-relevel.tsv (only added lines; no existing line changes), then record each seen failing: `regression.py red ID --break 'rm -f skills/workflow-health/scripts/rulebook.py .loop/rules.tsv docs/wiki/Rules.md'`; rulebook-adopter instead with pageformat.py and docs.py as they are at base 19f418f4.
5. Run the docs check; regenerate Tests or Viewer, with the docs tool only, if it names them. Run the package check.
6. No merge until the owner's approval of the final Rules page text is recorded. Then its date goes in the page's Revisions and the words "draft, not yet approved" are removed.

## Test rows

All: level land, category criterion, command `bash dev/toy/test-rulebook.sh CASE`, pass or fail by exit status, goal column `v130-rules-as-requirements:N` with N the done line in the table.

| Row | Done line | Shows |
|---|---|---|
| rulebook-file | 1 | each missing field, bad value, bad ID, repeated ID, removed ID, reworded ID, unknown "enforced by" ID, home path and email address in the words fails and is named; a good file passes |
| rulebook-marks | 2 | PASS newer is met; FAIL newer is not met, also beside a later PASS on a second row; no row, skipped, older pass, older fail and a dated result under two days are not checked; an edit to a continuation line makes a pass stale; status, date and commit come from one record; a `red --break` run counts for nothing; a row another item owns (any of the three links) is refused |
| rulebook-hints | 3 | every not met item has a suggestion; every not checked item names its next step, one case per reason |
| rulebook-moves | 4 | moves keep their dates and show for an active rule on the page; a dropped move, a broken chain and a changed enforcement with no move each fail, also when committed straight to the base branch; a retired rule leaves the active table and stays on the page |
| rulebook-output | 5 | one line per feature naming only not met items; the page holds the full table; a missing page or markers write nothing, say what to add and exit 1; no rules and no requirements says nothing to check and exits 0 |
| rulebook-same | 5 | two runs on the same inputs change no byte, each within 1 minute |
| rulebook-page | 6 | the first line is `<!-- workflow-docs -->`; the page has the 10 sections in order, "Principle: 2 Sensed", RULE-1 to RULE-6, within FEAT-8's limits; docs.py reports no finding for it |
| rulebook-adopter | 6 | a Rules.md with the line `<!-- rules:begin -->` is treated as generated (not UNMAPPED); one without it gets the same docs-check and publish result as with the base's pageformat.py and docs.py |
| rulebook-package | 7 | the package check passes with rulebook.py in it, and the other 8 rows exist, each with a seen-failing date |

## Time limits

- `health.py status`: 1 minute on this repo; each git call in it: 2 minutes.
- Each test row, and the whole toy script: 5 minutes.
- Goal: 710 active minutes (the goal file's ETA).

## Done lines

1. **Done line 1** (one line per rule; bad line or reused ID fails and is named): the rules-file format and check above. Row rulebook-file.
2. **Done line 2** (met, not met, not checked with evidence; own test; older test): the items-and-marks table and freshness rule above. Row rulebook-marks.
3. **Done line 3** (suggestion, or the check that would show it): the last column of that table, on the page for every such item. Row rulebook-hints.
4. **Done line 4** (moves with dates; retired stays on the page): the `moves` and `retired` columns, the base comparison, the retired table. Row rulebook-moves.
5. **Done line 5** (one line per feature, full table on the page): `health.py status` steps 2 and 3. Row rulebook-output.
6. **Done line 6** (Rules page, spec ID RULE, feature layout, owner approval): the draft above in docs/wiki/Rules.md; the approval is the PENDING line below and no test stands in for it. Row rulebook-page.
7. **Done line 7** (a row per done line seen failing; package line): the table of rows, build step 4, and the package check. Row rulebook-package.

## Risks

- Only 4 of the 197 spec requirement IDs have a row naming them today, so a first status check marks nearly every requirement not checked. That is the true state; the per-feature count keeps it visible.
- 309 of 956 run records hold a commit. The others fall back to the date rule, which marks same-day results not checked.
- `GENERATED` ships with the docs skill, so the entry is limited to a page with the rules marker line; another repo's page that copies that line is treated as this one.
- The docs check no longer reads docs/wiki/Rules.md, so row rulebook-page is what holds its layout.
- The status check writes a tracked file; commit it or discard it before a test lane.
- A row with a spec requirement's ID as its goal passes the docs check, but `health.py check` calls the ID undefined (it reads old "Requirements" sections only; 4 such rows exist today). This goal does not change that rule.
- `docs.py publish` refuses the whole publish when a generated page lacks the line `<!-- workflow-docs -->`, so a page with the rules marker must start with it (row rulebook-page holds ours).
- health's enforce.py reads `GENERATED` in its own process and sees it without `"Rules"`. If the build finds that it then reports Rules.md, stop and ask: that file is not allowed.

## Not in scope

board_status.py (owned by v130-local-test-fallback), .loop/health-rules.json, any change to `health.py check`, the owner's rules themselves, new test rows for existing requirements, `status --no-write`, a `status` line in skills/workflow-health/SKILL.md's Command map, and the health row rule for spec IDs (outside the files or scope of this goal; follow-ups).

## For the owner and console

Touches widened by the console's scope word, console allow 2026-12-08 13:23: "skills/workflow-docs/scripts/pageformat.py: the one "Rules" GENERATED entry." "docs/wiki/Tests.md, Viewer.md and Viewer.html: only as the docs tool regenerates them, and only if its check names them stale. Never hand-edited. This is not Viewer work, which stays stopped." ".loop/regression-relevel.tsv ... T2 merges first." "T1 and T2 never write that file at once. T2 merges first; T1 merges main in afterwards." "The adopter risk is fixed inside T2, not accepted: the entry applies only to a Rules.md that carries the rules marker line, so another repo's own Rules.md and its wiki publishing are left alone. If that needs skills/workflow-docs/scripts/docs.py, docs.py joins Touches for that one check only, with its own test row seen failing on the old code."

PENDING: The owner's call: approve the Rules page text (spec ID RULE, principle 2 Sensed) before it merges, including that `health.py status` writes its table into this hand-written source page (done line 5 asks for it; FEAT-1 otherwise keeps generated parts out of source pages) and that every rule's words are published with the wiki.

<!-- autoplan-accepted:ceo -->
- docs/wiki/Rules.md starts with the line `<!-- workflow-docs -->`, and row rulebook-page fails without it.
- Own tests are linked in a way the docs check accepts: a `test` column for rules, the page Tests table for RULE requirements, the goal column for spec requirements.
- An unrecorded change of enforcement or home fails; every result older than the item's last change, pass or fail, is not checked.
- Missing rules file, missing page and bad markers each have a stated output and exit code; table columns, evidence format and `|` escaping are stated.
- An eighth row, rulebook-same, is RULE-6's own test; the new rows' goal column is `v130-rules-as-requirements:N`.
- The follow-ups are listed as not in scope; the owner approval line names the generated table inside the source page.
<!-- /autoplan-accepted:ceo -->
## Review

Three reviews, each by one fresh read-only reader given only the goal, design and plan files and reading all three whole. They read the plan before the changes listed here; the changed plan has had no second reading. The red-team pass has not run. Outside voice (Codex): skipped by the owner's rule.

### CEO

1. pageformat.py, Tests.md, Viewer.md and Viewer.html are outside the goal's Touches. Changed: allowed by console allow 2026-12-08 13:23 (above).
2. The `GENERATED` entry ships to every repo: another repo's own Rules.md without the marker would stop all wiki publishing, and with it would be published and not docs-checked. Changed: the entry applies only to a page with the rules marker line; docs.py and row rulebook-adopter added.
3. Done lines 4 and 1: history dropped by a commit on the base branch passes. Changed: the rules file is compared with every committed version; rulebook-moves commits a dropped move on base.
4. Done line 2: "own test" was not exclusive across the goal column, the `test` column and the Tests cell. Changed: a row already owned through any of the three is refused; rulebook-marks has the case.

### Design

1. The same files are outside Touches, and the entry also stops the docs check reading Rules.md. Changed: the allow above; the risk is listed and row rulebook-page holds the layout.
2. Done line 4 and RULE-4: an active rule's moves were not on the page. Changed: a `moves` column, asserted by rulebook-moves.
3. Done lines 2 and 3: met and not met could both match. Changed: any own newer FAIL is not met and wins over PASS; two-row case.
4. Done line 3: the next step of a not checked item must fit its reason. Changed: one next step per reason, checked by rulebook-hints.

### Engineering with developer experience

1. Files outside Touches. Changed: the allow above.
2. Done line 2: a stale result could show met. Changed: status, date and commit come from one record; a `red --break` run is never read; a two-day UTC margin for dated results; blame covers the whole requirement block; cases in rulebook-marks.
3. Dropped history passes on the base branch. Changed: as CEO 3.
4. Rule ID format and the "enforced by" ID were never checked. Changed: `R` and a number with no leading zero; the ID must be a requirement on the home feature page.
5. `status` failed in a repo with no Rules.md. Changed: with nothing to check it exits 0; otherwise it names the path and the lines to add.
6. Rule words get published. Changed: the owner's approval line and How-to-use-Health.md say so; home folder paths and email addresses in words are refused.
7. Done line 6: nothing held the merge for approval. Changed: build step 6.

## Review record

### CEO review (autoplan phase 1), Step 0

Mode: SELECTIVE EXPANSION; approved decisions: none. Review depth: implementation-ready. Landscape web search: skipped, no web search in this brief (in-distribution knowledge only). Outside voice (Codex): skipped by the owner's rule.

Audit: base 19f418f4; the branch adds the goal file only; three stashes belong to other goals and are not touched; no TODOS.md; no TODO or FIXME in health.py, rules.py, pageformat.py or docs.py. No UI screens: the output is terminal lines and one markdown page.

0A. The problem is direct, not a proxy: the owner's rules live outside the repo, so none can be listed or checked. Doing nothing keeps every rule enforced by memory.

| Premise | Claim | Receipt | Verdict |
|---|---|---|---|
| P1 | .loop/health-rules.json holds no rule | .loop/health-rules.json:3 | holds |
| P2 | an unregistered Rules.md is UNMAPPED | skills/workflow-docs/scripts/docs.py:206 | holds |
| P3 | 4 of 197 spec IDs have a row naming them | .loop/regression.tsv:1 | holds, measured |
| P4 | 309 of 956 run records hold a commit | .loop/regression-runs.tsv:1 | holds, measured |
| P5 | health.py has 1,488 bytes of room | dev/package.py:48 | holds, measured |
| P6 | `health.py status` does not exist yet | skills/workflow-health/scripts/health.py:1 | holds |
| P7 | "the feature's page" in done line 5 is the Rules page | .loop/goals/v130-rules-as-requirements.md:6 | accepted: Touches names no other feature page |
| P8 | a GENERATED page is merely skipped by the docs tool | skills/workflow-docs/scripts/docs.py:361 | wrong: publish takes it too, and refuses a page without the marker line |

0B. Reuse: rules.py last_runs(), defects.py table() and wiki(), spec.py REQ and SECTIONS. Nothing is rebuilt; rulebook.py runs no rule and no test.

REALITY: premise-table finding 8 premises, 1 wrong (publish marker), unverified=0 skills/workflow-docs/scripts/docs.py:361
REALITY: already-done pass no commit on the local origin/main touches the new files or names them; refs not re-fetched (dry run only) .loop/goals/v130-rules-as-requirements.md:5
REALITY: surface-check pass `regression.py red ID --break` is in its --help; `health.py status` is new skills/workflow-regression/scripts/regression.py:1
REALITY: binding-decisions pass the branch decision search printed nothing .loop/goals/v130-rules-as-requirements.md:1
REALITY: numbers pass 4/197, 956/309, 18,992 and 19,104 bytes re-measured .loop/regression.tsv:1
REALITY: deferred-asks pass no linked issue .loop/goals/v130-rules-as-requirements.md:1
REALITY: pr-count pass one pull request; no ship-policy file .loop/goals/v130-rules-as-requirements.md:3

0C. Dream state.
```
CURRENT                       THIS PLAN                          12 MONTHS
rules in chats and notes ---> one tracked file, one command, --> every rule enforced by a feature's own
no met / not met view         met / not met / not checked        test; the list of hand rules near empty
```

0C-bis and 0E. Approaches (from the design): A, a new rulebook.py behind `health.py status` (chosen); B, rules inside .loop/health-rules.json (an exit code only: no words, home or history; console answer 4 forbids the change); C, rules written as requirements on spec pages (needs files outside Touches, and a rule with no feature has no page). A is the most complete; no close second.

0G. SELECTIVE EXPANSION. Complexity: 7 frozen files plus 4 conditional or one-line files, no new class or service; the three generated pages are touched only if stale.

| # | Candidate | Decision | Why |
|---|---|---|---|
| 1 | Marker line on Rules.md, asserted by rulebook-page | accepted (fix, in scope) | without it `docs.py publish` refuses everything |
| 2 | `status --json` | skipped | nothing reads it |
| 3 | `status --no-write` | deferred | done line 5 asks for the write; the risk is already listed |
| 4 | a command that adds a rule line | skipped | the owner writes rules; Non-goals |
| 5 | `status` in workflow-health SKILL.md Command map | deferred | outside the files this goal may touch (console answer 1) |
| 6 | a total line after the per-feature lines | skipped | done line 5 says one line per feature |

0I. Hour 1: the file format and check. Hours 2-3: freshness (blame, run commit, date) is the ambiguous part. Hours 4-5: the page registry, publish and package rules. Hour 6+: toy repos that need real commits and run records. Estimate: human team about 2 days; an agent with the skill folder's tools, inside the goal's 710 active minutes.

<!-- autoplan-accepted:ceo -->
- docs/wiki/Rules.md starts with the line `<!-- workflow-docs -->`, and row rulebook-page fails without it.
- Own tests are linked in a way the docs check accepts: a `test` column for rules, the page Tests table for RULE requirements, the goal column for spec requirements.
- An unrecorded change of enforcement or home fails; every result older than the item's last change, pass or fail, is not checked.
- Missing rules file, missing page and bad markers each have a stated output and exit code; table columns, evidence format and `|` escaping are stated.
- An eighth row, rulebook-same, is RULE-6's own test; the new rows' goal column is `v130-rules-as-requirements:N`.
- The follow-ups are listed as not in scope; the owner approval line names the generated table inside the source page.
<!-- /autoplan-accepted:ceo -->
<!-- autoplan-baseline-edits:ceo {"sourceSha256":"417d88481852408a8962225edd1391f4db864c044e43e48d469726e05fe18aee","replacements":[{"oldText":"```markdown\n# Rules: every rule I set is tracked until a feature enforces it\n","newText":"```markdown\n<!-- workflow-docs -->\n# Rules: every rule I set is tracked until a feature enforces it\n"},{"oldText":"the page has the 10 sections in order, \"Principle: 2 Sensed\"","newText":"the first line is `<!-- workflow-docs -->`; the page has the 10 sections in order, \"Principle: 2 Sensed\""},{"oldText":"Header row, then one rule per line, tab separated: `id, words, date, enforcement, home, moves, retired`.","newText":"Header row, then one rule per line, tab separated: `id, words, date, enforcement, home, moves, retired, test`. `test` is empty, or the .loop/regression.tsv row IDs that are this rule's own tests, joined by `, `."},{"oldText":"The check names the line number and the reason for: a wrong column count; an empty required field; a bad date, enforcement or home; words holding `<!--`; a repeated ID; a move chain whose last NEW differs from the line's value. Against the same file at the merge base with the base branch it also fails: an ID that is gone; changed words or date under an old ID; a move or retirement dropped. With no base copy it says the history was not compared.","newText":"The check names the line number and the reason for: a wrong column count; an empty required field; a bad date, enforcement or home; words holding `<!--`; a repeated ID; a move whose OLD is not the previous NEW, or a last NEW that differs from the line's value; a `test` row that .loop/regression.tsv does not hold, or that a second item also names. Against the same file at the merge base with the base branch it also fails: an ID that is gone; changed words or date under an old ID; a move or retirement dropped; an enforcement or home that differs from the base with no new dated move from the base value to the current one. With no base copy it says the history was not compared."},{"oldText":"Items are every requirement line on docs/wiki/spec-*.md and docs/wiki/Rules.md, and every rule that is not retired. An item's own tests are the .loop/regression.tsv rows whose goal column is exactly its ID. A row under an older ID that maps to the item is not its own; the evidence column names it.","newText":"Items are every requirement line on docs/wiki/spec-*.md and docs/wiki/Rules.md, and every rule that is not retired. An item's own tests: for a spec page requirement, the .loop/regression.tsv rows whose goal column is exactly its ID; for a rule, the rows its `test` column names; for a RULE requirement, the rows named in backticks at the start of its cell in the page's Tests table. A row whose goal is `R1` or `RULE-1` would turn the docs check red (criteria.py links only IDs registered in spec_data.tsv), so neither rules nor RULE requirements use the goal column. A row under an older ID that maps to the item is not its own; the evidence column names it."},{"oldText":"| met | an own row's last result is PASS and is newer than the item's last change, and no own row's last result is FAIL | empty |","newText":"| met | an own row's last result is PASS and is newer than the item's last change, and no own row has a newer FAIL | empty |"},{"oldText":"| not met | an own row's last result is FAIL | suggestion: run that row, read its failure, fix the code or the row |","newText":"| not met | an own row's last result is FAIL and is newer than the item's last change | suggestion: run that row, read its failure, fix the code or the row |"},{"oldText":"| not checked | no own row; never run; skipped; or every pass is older than the item's last change | the check that would show it: the row to add, or the row to run |","newText":"| not checked | no own row; never run; skipped; or every result, pass or fail, is older than the item's last change | the check that would show it: the row to run, or where to name a new row (a goal column of the ID for a spec requirement; the rule's `test` column; the Rules page Tests cell) |"},{"oldText":"1. Check the rules file. On failure print each named line, write nothing, exit 1.","newText":"1. Check the rules file. On failure print each named line, write nothing, exit 1. A repo with no .loop/rules.tsv has no rules: say so in one line and go on with the requirements."},{"oldText":"3. Replace the block between `<!-- rules:begin -->` and `<!-- rules:end -->` in docs/wiki/Rules.md with the full table (item, feature, enforcement, mark, evidence, suggestion or check) and a second table of retired rules with their moves. Missing or doubled markers: refuse, write nothing. The write is atomic and holds no run time, so the same inputs give the same bytes.","newText":"3. Replace the block between `<!-- rules:begin -->` and `<!-- rules:end -->` in docs/wiki/Rules.md with the full table, columns `item, feature, words, date, enforcement, mark, evidence, suggestion or check` (words, date and enforcement are filled for rules only), and a second table of retired rules, columns `item, words, date, retired, moves`. Evidence is `row STATUS date commit` for each own row, joined by `; `. A `|` in a cell is written `\\|`. A missing page, or missing or doubled markers: the feature lines still print, nothing is written, one line says why, exit 1. The write is atomic and holds no run time, so the same inputs give the same bytes."},{"oldText":"| RULE-1 | A line with no date, and a second R1, each fail the check and are named. |","newText":"| RULE-1 | `rulebook-file`: a line with no date, and a second R1, each fail the check and are named. |"},{"oldText":"| RULE-2 | A pass recorded before the requirement's last edit shows as not checked. |","newText":"| RULE-2 | `rulebook-marks`: a pass recorded before the requirement's last edit shows as not checked. |"},{"oldText":"| RULE-3 | A failing item shows a suggestion; an untested one names the row to add. |","newText":"| RULE-3 | `rulebook-hints`: a failing item shows a suggestion; an untested one names where to add its row. |"},{"oldText":"| RULE-4 | A retired rule is gone from the active table and listed with its moves. |","newText":"| RULE-4 | `rulebook-moves`: a retired rule is gone from the active table and listed with its moves. |"},{"oldText":"| RULE-5 | A feature with one failing and one untested item names only the failing one. |","newText":"| RULE-5 | `rulebook-output`: a feature with one failing and one untested item names only the failing one. |"},{"oldText":"| RULE-6 | Two runs give identical pages. |","newText":"| RULE-6 | `rulebook-same`: two runs give identical pages, each within the limit. |"},{"oldText":"dev/toy/test-rulebook.sh with the 7 cases below","newText":"dev/toy/test-rulebook.sh with the 8 cases below"},{"oldText":"4. Add the 7 rows","newText":"4. Add the 8 rows"},{"oldText":"All: level land, category criterion, command `bash dev/toy/test-rulebook.sh CASE`, pass or fail by exit status.","newText":"All: level land, category criterion, command `bash dev/toy/test-rulebook.sh CASE`, pass or fail by exit status, goal column `v130-rules-as-requirements:N` with N the done line in the table."},{"oldText":"| rulebook-marks | 2 | PASS newer is met; FAIL is not met; no row, skipped, older pass and same-day dated pass are not checked; another item's row never counts |","newText":"| rulebook-marks | 2 | PASS newer is met; FAIL newer is not met; no row, skipped, older pass, older fail and same-day dated result are not checked; another item's row never counts |"},{"oldText":"| rulebook-moves | 4 | moves keep their dates; a dropped move fails; a retired rule leaves the active table and stays on the page |","newText":"| rulebook-moves | 4 | moves keep their dates; a dropped move, a broken chain and a changed enforcement with no move each fail; a retired rule leaves the active table and stays on the page |"},{"oldText":"| rulebook-output | 5 | one line per feature naming only not met items; the page holds the full table; a second run changes no byte; missing markers write nothing |","newText":"| rulebook-output | 5 | one line per feature naming only not met items; the page holds the full table; missing markers write nothing and exit 1 |\n| rulebook-same | 5 | two runs on the same inputs change no byte, each within 1 minute |"},{"oldText":"rows rulebook-file to rulebook-page exist","newText":"the other 7 rows exist"},{"oldText":"- The status check writes a tracked file; commit it or discard it before a test lane.","newText":"- The status check writes a tracked file; commit it or discard it before a test lane.\n- A row with a spec requirement's ID as its goal passes the docs check, but `health.py check` calls the ID undefined (it reads old \"Requirements\" sections only; 4 such rows exist today). This goal does not change that rule."},{"oldText":"new test rows for existing requirements.","newText":"new test rows for existing requirements, `status --no-write`, a `status` line in skills/workflow-health/SKILL.md's Command map, and the health row rule for spec IDs (outside the files or scope of this goal; follow-ups)."},{"oldText":"PENDING: Approve the Rules page text (spec ID RULE, principle 2 Sensed) before it merges.","newText":"PENDING: Approve the Rules page text (spec ID RULE, principle 2 Sensed) before it merges, including that `health.py status` writes its table into this hand-written source page (done line 5 asks for it; FEAT-1 otherwise keeps generated parts out of source pages)."}]} -->
