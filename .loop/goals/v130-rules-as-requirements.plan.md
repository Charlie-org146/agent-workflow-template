<!-- /autoplan restore point: "<review tmp>/loop-v130-rules-as-requirements-autoplan-restore-20261208-125248.md" -->
## Implementation plan
# Plan: owner rules tracked like feature requirements (v130-rules-as-requirements)

Base 19f418f4. Goal file: .loop/goals/v130-rules-as-requirements.md (7 frozen done lines). Design: .loop/goals/v130-rules-as-requirements.design.md.

Files: skills/workflow-health/scripts/rulebook.py, skills/workflow-health/scripts/health.py, .loop/rules.tsv, docs/wiki/Rules.md, docs/wiki/How-to-use-Health.md, dev/toy/test-rulebook.sh, .loop/regression.tsv, skills/workflow-docs/scripts/pageformat.py, docs/wiki/Tests.md, docs/wiki/Viewer.md, docs/wiki/Viewer.html, skills/workflow-docs/scripts/docs.py, .loop/regression-relevel.tsv, docs/wiki/How-to-use-Documentation.md, docs/wiki/Documentation.md, docs/wiki/Health.md, docs/wiki/Home.md, README.md, .github/workflows/quick-checks.yml, .loop/kept/v130-rules-as-requirements.tsv
Lines: 700
Gates: docs check generated-page list, quick-checks page-approval step
Classes: none

## Console answers this plan follows

1. Beyond the frozen Touches, only the files named below with their reasons, allowed by console allow 2026-12-08 13:23, console allow 2026-12-08 13:56 and console allow 2026-12-08 14:04.
2. The Rules page text is a draft in this plan; the owner approves it before merge.
3. .loop/rules.tsv ships its header row only.
4. .loop/health-rules.json is not changed.

## What exists, and what is adopted

| Existing | Covers today | Use here |
|---|---|---|
| skills/workflow-health/scripts/rules.py | Fixed read-only health rules (freshness, tests, adoption, security, performance, hygiene, principle map); `last_runs()` reads each row's last status and date | Not used for freshness: the tracked run table stamps the commit of merge time, not of the run (completion.py:85-87). rulebook.py reads the lane record (below) |
| workflow-delivery private.py | `scan()` against the owner's private-name list; `HOME_DIR` and `LOCAL_PATH` patterns | Adopt all three |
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
| docs/wiki/How-to-use-Documentation.md, Documentation.md, Health.md, Home.md and README.md | Only as the docs tool regenerates them (console allow 2026-12-08 13:56), never by hand. Read from the code, not run: Documentation.md and Health.md are pointer pages the check never calls STALE (docs.py:188-189); only How-to-use-Documentation.md is expected STALE, and the restamp below clears it. |
| .loop/kept/v130-rules-as-requirements.tsv | Only as `audit.py restamp` writes it at build, never by hand (console allow 2026-12-08 14:04). It clears How-to-use-Documentation.md, and any Automation page the workflow change makes stale (.loop/docs.tsv:2), where the page's text still holds; where it no longer holds, stop and ask. |
| .github/workflows/quick-checks.yml | One cheap step only: the page-approval hold below (console allow 2026-12-08 14:04), with its hash and public-pattern checks (console rulings C4475). |

Read from the code, not run. Rejected: a .loop/docs.tsv row (the page would then be held to the old page format and fail it, unless marked as a guide page, which may hold no requirement); a spec_data.tsv row for Rules.md (viewer.py requires every registered ID to sit on a spec-*.md page).

## Approach

### A Rules page in another repo

The `"Rules"` entry applies only to a Rules.md that carries the rules marker line `<!-- rules:begin -->`. pageformat.py holds the entry and the function that adds it to `GENERATED` only when that whole line is in Rules.md of the configured wiki folder; it knows no repo root, so docs.py calls it at the one place it first has the root and folder, and counting.py, render.py and deployments.py read the same set in that process. Another repo's own Rules.md without the line, and its wiki publishing, are left exactly as today. Row rulebook-adopter.

Size: docs.py is 20,226 bytes, 254 under the 20,480 limit; its change is one call line, expected at most 100 bytes (at most 20,326). pageformat.py is 19,104 bytes and gains about 300. If docs.py cannot stay under, the build stops and reports; the limit does not change. Row rulebook-package.

`GENERATED` is a page name, so the docs check skips the whole page. The entry is there for the table block only: every line outside the block, the rule text included, is held by row rulebook-page to the approved text (below).

### Approval of the Rules page text

Approval is one Revisions line, `- Approved by the owner DATE, record ID, text SHA256`, where the hash covers all page text outside the rules markers except that line.

The hold is one step in .github/workflows/quick-checks.yml, the required check on main: while docs/wiki/Rules.md carries either rules marker line it fails unless the page holds exactly one `<!-- rules:begin -->` line and exactly one `<!-- rules:end -->` line, in that order; exactly one line starting `- Approved by the owner `, in its full shape (`DATE, record ID, text` and 64 hex digits); and between the markers only generated table lines and blank lines: the headers of the three tables `status --write` writes, their separator lines, and rows that start and end with `|` and have their header's column count. It also fails when the page says "draft, not yet approved", no longer matches that line's text SHA256 (so a later rewrite needs a new approval), or holds a home path or an email address. Only public patterns run there (private.py's `HOME_DIR` and `LOCAL_PATH`, `~/` and an email pattern): the step calls no `scan()` and reads no list, and the private list never goes to GitHub or CI. No page, or no marker line, passes, so adopters are left alone. The block check is by shape: the step cannot recompute the marks, so a hand-written row of that shape would pass. It only adds failures (console rulings C4475). Row rulebook-hold.

Row rulebook-page fails on the draft, marker-pair, approval-line, block-line and hash conditions too; it runs in `regression-pr`, which is not required. Neither can prove who wrote the approval line: the record ID is checked by a person. Both stay red until the owner approves, so the owner reads the text on the branch.

### Rules file, .loop/rules.tsv

Header row, then one rule per line, tab separated: `id, words, date, enforcement, home, moves, retired, test, check`. `test` is empty, or the .loop/regression.tsv row IDs that are this rule's own tests, joined by `, `. `check` says in one line what test would show the rule is kept; it is required while `test` is empty.

- `id`: `R` and a number with no leading zero (R1); anything else fails. Spec IDs have two letters or more, so they cannot collide.
- `enforcement`: `hand`, `script` or `tool`. `home`: a spec prefix that has a page (HLTH, RULE) or `no feature yet`.
- `moves`: empty, or `DATE enforcement OLD>NEW` and `DATE home OLD>NEW` entries joined by `; `.
- `retired`: empty, or `DATE`, or `DATE enforced by ID` when the home feature now enforces it. That ID must be a requirement on the rule's home feature page (matched with spec.py's `REQ`), or the line fails.
- A redaction is a `moves` entry `DATE words redacted`, with `[redacted]` in the words; the history comparison then accepts the changed words. It removes nothing from git history or an already published wiki.
- Words, `check` and every cell about to be written are refused when they match private.py's `HOME_DIR` or `LOCAL_PATH`, hold `~/` or an email address, or hit private.py's `scan()`. Files are named by repo-relative path only.

The check names the line number and the reason for: a wrong column count; an empty required field; a bad date, enforcement or home; words holding `<!--`; a repeated ID; a move whose OLD is not the previous NEW, or a last NEW that differs from the line's value; words holding a home folder path or an email address (the page is published); a `test` row that .loop/regression.tsv does not hold, or that another item already owns through any of the three links below (another rule's `test` column, a Rules page Tests cell, or a goal column holding a requirement ID). It also compares the file with every committed version on the base branch's first-parent history up to the merge base (on the base branch itself, up to HEAD), and fails: an ID that is gone; changed words or date under an old ID with no recorded redaction; a move or retirement dropped; an enforcement or home that differs from an earlier version with no later dated move leading to the current value. So a dropped move committed straight to the base branch still fails. It skips the compare, and says the history was not compared, only when the base tip is visible and has no .loop/rules.tsv, and no commit in that history holds it. When the base tip or its history cannot be seen (a shallow clone), the compare cannot be made and the check fails and says why, whether or not a visible commit holds the file. Once the base has the file the compare is required, and a miss fails: a commit or file that cannot be read. A base branch that cannot be read also fails.

### Items and marks

Items are every requirement line on docs/wiki/spec-*.md and docs/wiki/Rules.md, and every rule that is not retired. An item's own tests: for a spec page requirement, the .loop/regression.tsv rows whose goal column is exactly its ID; for a rule, the rows its `test` column names; for a RULE requirement, the rows named in backticks at the start of its cell in the page's Tests table. A row whose goal is `R1` or `RULE-1` would turn the docs check red (criteria.py links only IDs registered in spec_data.tsv), so neither rules nor RULE requirements use the goal column. A row under an older ID that maps to the item is not its own; the evidence column names it.

| Mark | When | Last column |
|---|---|---|
| not met | an own row's current lane result is FAIL or KNOWN (a failing row listed in .loop/regression-known.tsv). This wins over any PASS | suggestion: run that row, read its failure, fix the code or the row |
| met | not not met, no own row with a tracked FAIL lacks its own current, clean, non-flaky lane PASS, and an own row's current lane result is PASS, marked clean and not flaky | empty |
| not checked | every other case | the check that would show it, below |

A lane result is a row's entry in this branch's lane record (lanes.py `record_path` and `load`), which keeps each row's own commit, clean mark, flaky flag and status. It is current when the item reads the same at that commit as in the working tree: for a requirement, its line and indented continuation lines; for a rule, its words, date, enforcement, home and `test` column, all five. So an edit, a move or a deleted line makes it stale, committed or not. A SKIPPED entry, a flaky or unclean PASS, a stale entry and a missing record are never met. The tracked table never makes an item met: its commit is the one at merge time (completion.py:85-87) and it keeps an old PASS over a later skip (runs.py:88-89). A deliberate `regression.py red --break` run is never read as a result. A FAIL in the tracked table is shown in the evidence column, marked `tracked`, and is evidence only: it never marks an item not met, and while its row has no current clean PASS of its own the item is not checked unless a current lane result makes it not met.

Last column of a not checked item: for a spec or RULE requirement it quotes that ID's line from its page's Tests table (all 197 spec IDs have one); for a rule, its `check` text or its `test` row IDs. Then the next step: run the named row; commit the change; or repair the file, named by repo-relative path. It never suggests naming a spec ID in a goal column, which `health.py check` would fail.

### `health.py status`

`status` alone is read-only: it checks and prints. Only `status --write` writes the page; the build step runs it and commits the result.

1. Check the rules file. On failure print each named line, write nothing, exit 1. A repo with no .loop/rules.tsv has no rules: say so in one line and go on with the requirements. With no rules and no requirements, print `nothing to check`, write nothing, exit 0.
2. Print one line per feature, in prefix order, then `no feature yet`: `HLTH: not met HLTH-2, HLTH-4 (3 of 6 not checked)` or `HLTH: not met none (5 of 6 not checked)`. Only not met items are named; the count names none and keeps an unchecked feature from reading as clean.
3. With `--write` only: replace the block between `<!-- rules:begin -->` and `<!-- rules:end -->` in docs/wiki/Rules.md with the full table, columns `item, feature, words, date, enforcement, moves, mark, evidence, suggestion or check` (words, date, enforcement and moves are filled for rules only), and a second table of retired rules, columns `item, words, date, retired, moves`. Evidence is `row STATUS date commit` for each own row, joined by `; `. A `|` in a cell is written `\|`. A missing page, or missing or doubled markers: the feature lines still print, nothing is written, one line names the page path and the lines to add (`<!-- workflow-docs -->` first, then the two rules markers), exit 1. The write is atomic and holds no run time, so the same inputs give the same bytes. The block names the commit it was computed at, in a one-row table headed `computed at`, and holds nothing but that table, the full table, the retired table and blank lines. The retired table has a `mark` column: a rule retired as "enforced by ID" shows that requirement's current mark, so it stays watched. A cell that fails the private-name or path refusal above, or a scan that is not clean (no list included), writes nothing and exits 1. The missing-lines message begins "if this page is meant for rules".
4. Exit 0 when the status ran, whatever the marks.

`health.py check` does not change and stays read-only. health.py gains the `status` parser with `--write` and one usage line, about 300 bytes of its 1,488 bytes of room. rulebook.py stays under 20,480 bytes and runs `--help` alone (sibling imports are inside functions).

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
```

## Build steps

1. dev/toy/test-rulebook.sh with the 11 cases below, each on a throwaway git repo with HOME set to a new empty folder (case real reads this repo's rules file and builds the two throwaway repos of its other cases). All fail.
2. rulebook.py: read and check the rules file, with the history compare required once the base has the file; then items and marks (KNOWN counts as FAIL, a tracked FAIL is evidence only, a rule's five columns decide freshness); then the output and page write.
3. The quick-checks.yml step (draft, one marker pair, one full approval line, only table lines in the block, text hash, public patterns); health.py `status`, with the `computed at` table; .loop/rules.tsv header; docs/wiki/Rules.md; the `status` row in How-to-use-Health.md, which also says every rule's words are published with the wiki; the pageformat.py entry and the one docs.py check that applies it.
4. Add the 11 rows and their levels in .loop/regression-relevel.tsv (only added lines; no existing line changes; a level the pull request run selects), then record each seen failing with the changed code undone: new files removed and health.py as at base 19f418f4; for rulebook-adopter, pageformat.py and docs.py as at base; for rulebook-hold, quick-checks.yml as at base.
5. Run `health.py status --write` and commit the page. Run the docs check; regenerate any page it names, with the docs tool only; restamp with `audit.py restamp v130-rules-as-requirements PAGE` where a guide page's text still holds. Run the package check.
6. No merge until the owner approves the final Rules page text: the quick-checks step is red until the approval line, with the hash of the final text, is in the page's Revisions and the words "draft, not yet approved" are removed; a later change of that text turns it red again.

## Test rows

All: level land, category criterion, command `bash dev/toy/test-rulebook.sh CASE`, pass or fail by exit status, goal column `v130-rules-as-requirements:N` with N the done line in the table.

| Row | Done line | Shows |
|---|---|---|
| rulebook-file | 1 | each missing field, bad value, bad ID, repeated ID, removed ID, reworded ID, unknown "enforced by" ID, home path and email address in the words fails and is named; a good file passes |
| rulebook-marks | 2 | a current clean lane PASS is met; a current FAIL is not met, also beside a PASS on a second row; a current KNOWN is not met, also beside such a PASS; an older tracked FAIL with no current lane result is not checked, shown as evidence marked `tracked`, also beside a current PASS on a second row; a PASS recorded before the rule moved (enforcement or home), or before its words, date or `test` column changed, is not checked; no row, no record, SKIPPED, flaky PASS, unclean PASS and a PASS only in the tracked table are not checked; an edited or deleted continuation line makes a PASS stale; a `red --break` run counts for nothing; a row another item owns (any of the three links) is refused; met is shown through a rule's `test` column, a RULE requirement's Tests cell and a spec requirement's goal-column row |
| rulebook-hints | 3 | every not met item has a suggestion; every not checked requirement quotes its Tests-table line, every not checked rule its `check` or row; a rule with neither fails the file check; no hint suggests a goal column |
| rulebook-moves | 4 | moves keep their dates and show for an active rule on the page; a dropped move, a broken chain and a changed enforcement with no move each fail, also when committed straight to the base branch; a retired rule leaves the active table and stays on the page with its enforcing requirement's mark; a recorded redaction passes the history comparison, an unrecorded rewording does not |
| rulebook-output | 5 | one line per feature naming only not met items; `status` alone changes no file; `--write` puts the full table and its commit on the page; a home path, `~/`, email address, listed private name or missing name list writes nothing and exits 1; no absolute path is ever written; a missing page or markers write nothing, say what to add and exit 1; no rules and no requirements says nothing to check and exits 0 |
| rulebook-same | 5 | two `--write` runs on the same inputs change no byte, each within 1 minute |
| rulebook-page | 6 | the first line is `<!-- workflow-docs -->`; the page has the 10 sections in order, "Principle: 2 Sensed", RULE-1 to RULE-6, within FEAT-8's limits; docs.py reports no finding for it; it fails on "draft, not yet approved", on no approval line and on text that no longer matches the approved hash; on copies of the page it also fails with a second marker pair, an unclosed begin marker, added text inside the block, or a second or cut-short approval line |
| rulebook-adopter | 6 | a Rules.md with the line `<!-- rules:begin -->` is treated as generated (not UNMAPPED); one without it is still reported UNMAPPED and is not taken by publish |
| rulebook-hold | 6 | the quick-checks step, run from the workflow file: no page and no marker pass; marker with draft, with no approval line, with text that no longer matches the approved hash, with a home path or email address, with a second marker pair, with an unclosed begin marker, with added text inside the block, or with a second or cut-short approval line fails; marker with a matching approval line and no draft passes, with no private-name list present |
| rulebook-real | 1 | the rules-file check passes on this repo's own .loop/rules.tsv, with the history compared whenever the base has the file; in throwaway repos, a visible base tip with no .loop/rules.tsv passes and says the history was not compared; a base that has it, where the compare cannot be made (a shallow clone), fails; and a shallow clone with no .loop/rules.tsv in any visible commit fails too |
| rulebook-package | 7 | the package check passes with rulebook.py in it, docs.py stays under the limit, and the other 10 rows exist, each with a seen-failing date |

## Time limits

- `health.py status`: 1 minute on this repo; each git call in it: 2 minutes.
- Each test row, and the whole toy script: 5 minutes.
- Goal: 710 active minutes (the goal file's ETA).

## Done lines

1. **Done line 1** (one line per rule; bad line or reused ID fails and is named): the rules-file format and check above. Rows rulebook-file and rulebook-real.
2. **Done line 2** (met, not met, not checked with evidence; own test; older test): the items-and-marks table and lane-record freshness above. Row rulebook-marks.
3. **Done line 3** (suggestion, or the check that would show it): the last column of that table, on the page for every such item. Row rulebook-hints.
4. **Done line 4** (moves with dates; retired stays on the page): the `moves` and `retired` columns, the base comparison, the retired table. Row rulebook-moves.
5. **Done line 5** (one line per feature, full table on the page): `health.py status` steps 2 and 3, the table by `--write`. "The feature's page" is read as the Rules page. The owner answered item 80 (below): "a status check" means that run. Row rulebook-output.
6. **Done line 6** (Rules page, spec ID RULE, feature layout, owner approval): the draft above in docs/wiki/Rules.md; the approval is the PENDING line below, held by the quick-checks step. Rows rulebook-page, rulebook-adopter and rulebook-hold.
7. **Done line 7** (a row per done line seen failing; package line): the table of rows, build step 4, and the package check. Row rulebook-package.

## Risks

- Only 4 of the 197 spec requirement IDs have a row naming them today, so a first status check marks nearly every requirement not checked. That is the true state; the per-feature count keeps it visible.
- The lane record is local to one worktree and branch and is dropped when the merge base moves, so most items will read not checked on another machine or after a rebase. That is the safe side.
- `GENERATED` ships with the docs skill, so the entry is limited to a page with the rules marker line; another repo's page that copies that line is treated as this one.
- The docs check no longer reads docs/wiki/Rules.md, so row rulebook-page is what holds its layout.
- `status --write` writes a tracked file; commit it or discard it before a test lane.
- A row with a spec requirement's ID as its goal passes the docs check, but `health.py check` calls the ID undefined (it reads old "Requirements" sections only; 4 such rows exist today). This goal does not change that rule.
- `docs.py publish` refuses the whole publish when a generated page lacks the line `<!-- workflow-docs -->`, so a page with the rules marker must start with it (row rulebook-page holds ours).
- health's enforce.py reads `GENERATED` in its own process and sees it without `"Rules"`. If the build finds that it then reports Rules.md, stop and ask: that file is not allowed.

## Not in scope

board_status.py (owned by v130-local-test-fallback), .loop/health-rules.json, any change to `health.py check`, the owner's rules themselves, new test rows for existing requirements, `status --no-write`, a `status` line in skills/workflow-health/SKILL.md's Command map, and the health row rule for spec IDs (outside the files or scope of this goal; follow-ups).

## For the owner and console

Touches widened by the console's scope word, console allow 2026-12-08 13:23: "skills/workflow-docs/scripts/pageformat.py: the one "Rules" GENERATED entry." "docs/wiki/Tests.md, Viewer.md and Viewer.html: only as the docs tool regenerates them, and only if its check names them stale. Never hand-edited. This is not Viewer work, which stays stopped." ".loop/regression-relevel.tsv ... T2 merges first." "T1 and T2 never write that file at once. T2 merges first; T1 merges main in afterwards." "The adopter risk is fixed inside T2, not accepted: the entry applies only to a Rules.md that carries the rules marker line, so another repo's own Rules.md and its wiki publishing are left alone. If that needs skills/workflow-docs/scripts/docs.py, docs.py joins Touches for that one check only, with its own test row seen failing on the old code." Beside it, console allow 2026-12-08 13:56: "TOUCHES, my scope word: the three doc pages the docs check names STALE, and the README and Home generated blocks, are allowed only as regenerated by the docs tool, never hand-edited." And console allow 2026-12-08 14:04: "Take (i), by my scope word. .github/workflows/quick-checks.yml joins Touches for one cheap step only. The step fails while docs/wiki/Rules.md carries the rules:begin marker and says draft or lacks the owner's approval record. No page, or no marker, passes, so adopters are left alone. It makes the check stricter, not looser. (ii) is a ruleset change: the owner's, not taken." ".loop/kept/v130-rules-as-requirements.tsv is allowed only as written by audit.py restamp at build, never by hand."

The owner's answer (item 80, 2026-12-08 14:06): yes; 'given a status check' means the status --write run.
Not in scope: later goal: `health.py check` fails a test row whose goal is a spec requirement ID (defects.py), so new tests are not linked to spec requirements here and nearly all of the 197 stay not checked. Done line 2's met path is shown by its own row without changing defects.py: rulebook-marks makes an item met through a rule's `test` column, through a RULE requirement's Tests cell and, for a spec requirement, through a goal-column row in a throwaway repo. So this is not left as a finding for pass 2.
Not in scope: later goal: nothing runs `status --write` on a schedule or in CI, so the published table is as old as the commit it names.
Known limit: a hand-written row of table shape inside the generated block passes the shape check; the tool's own output is unaffected and no done line breaks; it goes to the pull request's gap list.
PENDING: The owner's call: approve the Rules page text (spec ID RULE, principle 2 Sensed) before it merges, including that `status --write` writes the table into this hand-written source page (done line 5 asks for it; FEAT-1 otherwise keeps generated parts out of source pages) and that every rule's words are published with the wiki, with this remaining gap: a private name in a rule's words is caught only where the list runs, and a hand docs.py publish scans nothing.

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

### Red-team pass 1 (not recorded)

One fresh reader of the recorded plan; 28 findings. These answers replace any earlier one they differ from. No reader has seen the revised plan.

Done lines that may not be met as frozen: none known. Owner item 80 is answered: "given a status check" means the `status --write` run.

1. R DL1: the file check ran only inside `status` on toy repos. Answer: row rulebook-real on the real file; it passes without a history compare only when the base has no .loop/rules.tsv, and once the base has it a missed compare fails (pass 2, finding 4). (Test rows; Rules file)
2. R DL2: the run table's commit can be later than the run. Answer: freshness from the lane row's own commit; a tracked FAIL is evidence only and leaves the item not checked, and only a current lane result marks not met (pass 2, finding 2). (Items and marks)
3. R DL2: blame misses a deleted line. Answer: the block's text is compared at that commit. (Items and marks)
4. R DL2: a later skip or a flaky pass showed met. Answer: neither is met. (Items and marks)
5. R DL3: an item with no row named no check. Answer: it quotes its Tests-table line, or the rule's `check`. (Items and marks)
6. R DL4: a rule retired to an unmet requirement was unwatched. Answer: the retired table shows that requirement's mark. (`health.py status`)
7. A DL5: "the feature's page" is read as the Rules page. Answer: stated; the owner answered item 80. (Done lines)
8. R DL6: nothing mechanical held the approval. Answer: the quick-checks step. (Approval of the Rules page text)
9. A DL7: the break left health.py's new command in place. Answer: the break puts health.py back to base. (Build steps)
10. R TOUCHES: pages would go stale outside the allow. Answer: console allows 13:56 and 14:04, docs tool and restamp only; from the code only How-to-use-Documentation.md of the named three goes stale. (Files beyond the frozen Touches)
11. R TOUCHES: a full render rewrites README and Home blocks. Answer: allowed as regenerated only. (Files beyond the frozen Touches)
12. R TOUCHES: docs.py has 254 bytes. Answer: one call line, at most 100; stop if over. (A Rules page in another repo)
13. A ADOPTER: left alone, with a whole-line match; the message could invite handing over a page. Answer: whole line, and the message is conditional. (A Rules page in another repo; `health.py status`)
14. R SPEC-ID: the goal-column hint would turn health red. Answer: no such hint; the link limit is not in scope, a later goal. (Items and marks; For the owner and console)
15. R SPEC-ID: unproven items hide behind a count; home checks must read spec lines. Answer: "N of M not checked", and spec.py `REQ`. (`health.py status`; Rules file)
16. R OWNER: build step 6 did not hold the merge. Answer: the step in `quick-checks`, the required check on main. (Approval of the Rules page text)
17. R SAFETY: a private name could be published. Answer: private.py's scan and patterns before any write; the required step runs the public patterns; the gap is named in the owner's approval ask. (Rules file; For the owner and console)
18. R SAFETY: history blocked scrubbing. Answer: a recorded redaction. (Rules file)
19. R SAFETY: an absolute source path could reach the page. Answer: repo-relative names only, others refused. (Rules file)
20. R: row rulebook-adopter was pinned to the base commit. Answer: it asserts behaviour directly. (Test rows)
21. B1: approved text could be rewritten with every check green. Answer: the required step compares the approved text's hash, and so does row rulebook-page; the hash leaves out the block and the approval line, so both also require one marker pair, one full approval line and only table lines in the block (pass 2, finding 5). (Approval of the Rules page text)
22. B2: health is read-only and `status` wrote a page. Answer: writes only under `--write`. (`health.py status`)
23. B2: the table goes stale silently. Answer: it names its commit; a schedule is not in scope, a later goal. (`health.py status`; For the owner and console)
24. C: fail the page row while draft or unapproved. Answer: taken, and the required step added. (Approval of the Rules page text)
25. C: a land row on the real rules file. Answer: taken, with the history compare required once the base has the file (pass 2, finding 4). (Test rows)
26. C: reuse private.py and allow redaction. Answer: taken. (Rules file)
27. C: quote the Tests-table line. Answer: taken. (Items and marks)
28. C: use each lane row's own commit and compare text. Answer: taken, from the lane record; the tracked table's commit never decides freshness and its FAIL is evidence only (pass 2, finding 2). (Items and marks)

### Red-team pass 2 (not recorded)

1. A failing row listed as known was recorded KNOWN and did not mark not met. Fix: a current KNOWN counts as FAIL. Row rulebook-marks.
2. A FAIL from the tracked table marked not met with no current result. Fix: evidence only, the item not checked. Row rulebook-marks.
3. A moved rule kept an old PASS. Fix: words, date, enforcement, home and test column must all match. Row rulebook-marks.
4. The history compare could be skipped. Fix: skipped only when the base tip is visible and has no rules file; a shallow clone or any other miss fails. Row rulebook-real.
5. Text could enter the approved page through the markers or the block. Fix: one marker pair, one full approval line, only table lines in the block. Rows rulebook-hold and rulebook-page.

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
