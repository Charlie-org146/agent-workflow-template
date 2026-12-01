# Plan: retire-safe

Files: skills/workflow-delivery/scripts/dlf.py, skills/workflow-delivery/scripts/safety_scan.py, skills/workflow-delivery/scripts/start_answer.py, skills/workflow-delivery/scripts/outcomes.py, docs/wiki/spec-SAFE.md, docs/wiki/Home.md, docs/wiki/Viewer.md, docs/wiki/Viewer.html, README.md, skills/workflow-docs/scripts/spec_data.tsv, dev/toy/test-dlf-stops.py, dev/toy/test-dlf-wire.py, dev/toy/test-dlf-mutations.py, dev/toy/test-one-review-decide.py, dev/toy/test-one-review-start.py, dev/toy/test-one-review-findings.py, dev/toy/test-r22-judge.py, dev/toy/test-task-start.py, dev/toy/test-retire-safe.py, dev/toy/test-owner-pending-never-auto.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: about 450
Gates: none
Classes: none

## Claims checked against the code (read-only)

- The class list is `dlf.SAFETY` (dlf.py:148), seven names; `WORDS` and `PATHS` key off it, by name and by index (`SAFETY[3]` private data, `SAFETY[6]` tests loosened in `classify`/`settle`).
- `safety_scan.py` unpacks all seven (`DELETE, MONEY, SECURITY, PRIVATE, STEWARD, PROMISE, TESTS = dlf.SAFETY`), so it moves with dlf.py.
- `start_answer.py:41` and `outcomes.py:105,326` only validate a class against `dlf.SAFETY`; they change only if their text names a dropped class.
- The private-name scan, hooks and rulesets (SCAN, GUARD, ACCS) are separate files and are not edited. The SECRET-in-diff path in `dlf.classify` belongs to the dropped private-data class; the private-name scan stays the guard (done line 4).
- Out: workflow-monitoring mailbox.py, schedule_load.py, auto.py keep their stricter lists; the PR notes name them as a known follow-up.
- No file is deleted.

## Fixes from the plan readers (CEO, design, eng at b1427f354)

- F1 (design, CEO): `classify`, `label` handling and the start_answer/outcomes class checks accept the four retired names as legacy aliases that map to `other`, never `unclassifiable`, so an old record naming one neither hard-fails nor waits. A toy case pins it.
- F2 (design, eng): `WORDS` is rebuilt from a name-keyed dict and every `SAFETY[n]` becomes a name constant. The private-name path (dlf.py `settle`, the withheld wait text, outcomes.py `PRIVATE`) keeps its text withholding as a plain string, not a class: private data leaves the list (done line 1) but a refused private name still refuses and its text is still withheld (done line 4). The SECRET-in-diff branch of `classify` falls through to `other`.
- F3 (design, eng, CEO): `safety_scan.py` unpacks `DELETE, MONEY, TESTS`; `MORE`, `ACTS`, `SETTINGS` and the SECRET hit drop their dropped-class entries; the changed-Reviewed-requirement scan (`UNIT`, `changed_units`, `OUTSIDE`, the PROMISE finding) stops raising items and findings for the class. `ACTS[DELETE]`, `ACTS[MONEY]` and the TESTS entries stay exactly as they are. `PROMISE` stays a constant used by `start_answer.py:53` and `unapproved()` (the page-review gate of DLVR-2, which no done line names); it only leaves the safety list. Build reads `outcomes.py:174-180` and keeps its behaviour. The PR notes name this reading.
- F4 (eng): `dev/toy/test-dlf-mutations.py:50` matches the text `SAFETY[3] if safe(top, what) != what else `; it is edited to follow the new text and row `dlf-mutation-controls` stays unchanged. `docs/wiki/Home.md` carries the SAFE-1..3 text: refreshed with the docs render, not by hand. `test-full-auto-all.py` and `test-task-first-3.py` use the monitoring classes (out of scope) and are removed from Files; their rows are not touched.
- F5 (CEO, eng): spec-SAFE.md also changes the Tests row that says a small goal touching a security setting waits, to "A small goal that would spend money is sized large and waits for my word."; nothing else on the page changes except SAFE-1..3 and its hash row. The frozen Touches names `.loop/spec_data.tsv` (absent): the real file is `skills/workflow-docs/scripts/spec_data.tsv`, added by operation; the PR notes say so.
- F6 (eng, CEO): before any toy or row edit, build step 1 lists, per row, which toys the rows run and which dropped-class assertions they hold (rows around 581, 699, 701-704, 762-766, 784, 886). A row that checks only dropped classes is retired or rewritten; a row that mixes kept and dropped keeps its command and is not loosened (only the dropped assertion is removed, in the list sent for the rule-7 record). Risk tags in regression-relevel.tsv follow via `regression.py relevel`. Toys run first with the new code and changed only where red: test-owner-pending-never-auto, test-dlf-scan, test-dlf-cases, test-dlf-merge, test-dlf-ledger, test-dlf-release, test-delegated-records, test-ruled-test-close, test-not-taken-pr-diff.

## Fixes after red team 1 and the fix re-read (head 0265b56c8)

- G1 (F3 fail-open, re-read): `UNIT`, `changed_units`, `OUTSIDE`, `reviewed_units` and `read_diff`'s units list STAY: `unapproved()` (start_answer.py:308-322, the DLVR-2 page-review gate) takes its list from them, and removing them would let a changed Reviewed requirement pass unchecked. Only `diff_classes`' `for page, _ in units: hit(PROMISE, page)` and the PROMISE skip at outcomes.py:180 go (or stay as dead code). `SETTINGS` and `ACTS[SECURITY]` go with `SECURITY`. A toy case pins that a changed Reviewed unit with no approved item still blocks.
- G2 (F1 vs F3, red team): `PROMISE` is NOT aliased. Only the retired names security and sandbox settings, private data and steward merges map to `other`. `PROMISE` stays an accepted class name in start_answer.py:41, `cmd_decide` and the `classify` label so a requirement-change item still approves and still blocks an unapproved edit (a toy case pins both). The alias keeps the raw class string for `start_answer.py:53`; an alias opens no finding, so the loosened-test path is not diluted. The refusal text at start_answer.py:41-42 lists the three safety names plus the kept page-review item class; `cmd_decide --class security` maps to `other` on purpose.
- G3 (F2, red team): `settle` keeps an explicit non-class wait whenever `safe(top, what) != what` (line 257 tests `subject in SAFETY or subject in (WITHHELD_SUBJECT, "unclassifiable")`), with today's "text withheld" wait text, so a private name or a key-shaped value is never filed raw. A toy covers both a SECRET-shaped value and a private name. The PR notes say a SECRET pattern in a diff no longer raises a start-review item.
- G4 (red team): `docs/wiki/Viewer.md` and `Viewer.html` carry the SAFE-1 text; they are regenerated by the docs render with Home.md, not by hand. spec-DLVR.md:25 is not edited: the promise gate stays.
- H1 (red team 2): the legacy-alias and PROMISE mapping happen BEFORE the `classify` guard, so the guard text ` or cls and cls not in SAFETY + ("other",)` and the `retry(top, runs, slug)\n    subject = ` text survive byte for byte and `dev/toy/test-dlf-mutations.py` lines 31 and 52 still find their targets; if one cannot, that mutation string is edited with the rule-7 record and the row stays unchanged.
- H2 (red team 2, fresh reader): `dev/toy/test-owner-pending-never-auto.py` is in Files for one reason: its HOLD list (lines 88-100) is not weakened silently. A HOLD phrase held only by a retired class goes only by an edit under the console's rule-7 record, never silently; a phrase another rule still holds stays. The other toys of F6 run first and join Files only if red (named to operation before the edit).
- H4 (fresh reader): `README.md` carries the SAFE-1..3 text and the docs render rewrites it; it is refreshed only by the tool's render, never by hand, with Home.md, Viewer.md and Viewer.html. `docs/inventory/Principle-6-inventory.md` and `docs/findings-count-2026-12-01.md` are dated records and are left alone. Build confirms `ahead_ok` reaches `top` through `g`.
- H3 (red team 2): `dlf.ahead_ok` also declines when `safe(top, text) != text`, so a key-shaped PENDING is not approved ahead with deliver-first off; a toy case pins it. The PR notes say a wiki-page stop no longer waits as a promise.
- H5 (fresh reader 2, top's ruling A): `owner_gate.py:65` (the owner-pending-never-auto hold, via `dlf.safety_named`) and `board_model.py:386` (the one-review break refusal) keep their own FULL seven-class text scan: `safety_scan` keeps a full `text_classes` (all seven WORDS, MORE and SETTINGS entries, kept under their own names for these two callers) and only the start-review items, findings and closes narrow. So the unpack/`MORE`/`ACTS`/`SETTINGS` trimming of F3 applies to the item/finding/close paths and `diff_classes`, not to `text_classes` as these two read it. No monitoring file changes (board_model.py is read, not edited). The toy gets a red-first case: a PENDING naming only a security word is still held with auto_approve on, through `owner_gate`. `dlf.safety_named` (dlf.py:332-334) is unchanged in effect.
- H6 (fresh reader 3, console C1111): the full seven-class text scan stays under the name `text_classes` and reads a separate seven-name table that only it, `owner_gate.py:65` and `board_model.py:386` use (`dlf.ALL_SAFETY`, the seven `WORDS` and `PATHS` entries kept as they are today); step 2 and F2 shrink only `dlf.SAFETY` (the class list that items, findings and closes use) and the `WORDS`/`PATHS` that `classify` reads. A new narrowed scan `item_classes` (three kept classes) is what the four narrowing call sites switch to: `start_answer.py:65` (`numbered`), `outcomes.py:106` (`settle`), `outcomes.py:140` and `outcomes.py:144` (`answered`); the plan's earlier claim that outcomes.py only validates against `dlf.SAFETY` was wrong for these four. `outcomes.settle` with `PRIVATE` gone still withholds text through `WITHHELD` and opens no finding. Console condition, kept in its meaning: "A PENDING held by owner_gate's or board_model's seven-class scan is never AUTO-approved; a console record can answer it as under #6025, not only the owner's typing." The new toy covers both halves, red first: (1) a PENDING naming only a security word is held with auto_approve on; (2) a console record answers it as #6025's path allows. `test-dlf-wire.py:77` (WAITING ... security) needs a rule-7 edit.
- H7 (fresh reader 4): the new toy's red run is a naive step 2 (shrinks `SAFETY` without `ALL_SAFETY`), seen failing half (1), then green with H6; half (2) runs the real entry point `goal.py answer` with a console record (the `LOOP_CONSOLE_RECORDS` path of `ruled.py` that owner-pending-never-auto-2 / #6025 uses; build names the exact call from `goal.py:186` and `ruled.py` and pins it in the toy). `test-dlf-wire.py:138` ("approve it" held with `.claude/settings.json` touched, held by the stop table's path rule, not the text gate) becomes taken under done line 1 and is listed for the rule-7 record with `:77`; lines 137 and 146 are text-based and stay held through `ALL_SAFETY`. `safety_scan.action` stays on the full scan. The plan keeps two `MORE`/`SETTINGS` tables, one full (for `text_classes`) and one narrowed (for `item_classes` and `diff_classes`).

## Build steps

1. Toy first, `dev/toy/test-retire-safe.py` (`# windows: ok`): a security-settings item no longer stops a start; a money item still does; a deleting-what-cannot-be-restored item still does; a loosened test still opens a finding; a private name is still refused by the scan. Seen red on today's code, then green.
2. dlf.py: SAFETY keeps three names (deleting, money, tests loosened or deleted); WORDS and PATHS drop the four that leave; index uses become name constants.
3. safety_scan.py: stop adding items, findings or closes for the four dropped classes; money, deletes and loosened tests unchanged.
4. spec-SAFE.md: SAFE-1 text exactly as start item 1 gives it; SAFE-2 and SAFE-3 narrowed to that list; hash row in spec_data.tsv.
5. Existing toys that name the dropped classes change only where they assert those classes; each changed assertion is listed for the console's rule-7 record and left uncommitted until it comes.
6. Regression rows that check only the dropped classes are retired or rewritten through regression.py, red first, each named in the PR; rows for the kept three stay unchanged.
7. The package and suite line.

## Test per done line

1: spec-SAFE and its hash row. 2: the new toy. 3: the rows plus the toy's three cases. 4: the private-name toy case. 5: start order. 6: package and suite.

## What could break

- Index uses of `SAFETY[n]` after the tuple shrinks (read each by name).
- A mixed row whose toy holds a dropped-class assertion beside a kept one (F6).
- Goals already holding a dropped class in a record.

## Out of scope

mailbox.py, schedule_load.py, auto.py; SCAN, GUARD, ACCS; any delete.

PENDING: none
