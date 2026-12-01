# Plan: findings-rulings

Files: docs/findings-rulings-batch-2026-12-01.md
Lines: 160
Gates: private-name scan
Classes: none

Design: the recorded idea step, approach A (one dated page, two tables, a recommended ruling per item). The page RECOMMENDS rulings and records none; nothing is closed here. Only operation closes a finding, through goal.py finding-close, with the record the ruling names. Touches is declared (docs/findings-rulings-batch-2026-12-01.md, by operation).

## Done lines (frozen, from the goal file)

(1) Each finding on the count page for a v1.1.0 goal is closed through the tool with a record, or marked "later" with a one-line reason; none closed without a record. (2) Findings in the safety classes and "a change to what a feature promises" are ruled by the owner, gathered as one batch; the rest are ruled by the owner or by the console under its rules. (3) Each of the 14 "Deferred red-team breaks" issues gets a recorded ruling: accepted, fixed in a named goal, or later. (4) The goal changes no code, no test and no requirement text. (5) The package line.

## Implementation

1. Inputs, read only: docs/findings-count-2026-12-01.md (the merged count page: 31 Mac and 2 PC open findings, 34 open v1.1.0 issues), the full finding texts through the tool's own finding reader (`outcomes.findings` on each v110 goal's decisions file, read by a script that writes nothing in the repo), the 14 "Deferred red-team breaks" issues (#5860-#5866, #5869, #5874, #5875, #5877, #5881, #5886, #5887, by `gh issue view`, reads of this repo only), the branch history on origin/main (whether each goal merged, local git only), and the goals' run states (step and status). No network beyond those gh reads; no toy or probe is run (TD1965: any toy would run only in an isolated clone with its own HOME and .git).
2. The page docs/findings-rulings-batch-2026-12-01.md: a header (date, what it is, "recommends only; nothing here is a ruling or a record"), a counts table, part A, part B, and a closing list. Part A, owner only, holds ALL 33 findings (all are in the tool's seven safety classes: 25 "a change to what a feature promises", 4 "a test loosened or deleted", 1 "steward merges", 1 "security and sandbox settings", and the 2 PC promise rows), grouped by goal; inside a goal the same question recorded at several stages (spec-in-2 records one question at plan, review and qa) is one GROUP row that lists every finding number it covers. Each row: goal, finding numbers, class, a one-line text (the finding's text collapsed and cut at 140 characters at a word, as on the count page), the checked fact, the RECOMMENDED RULING and a one-line reason. Part B holds the 14 "Deferred red-team breaks" issues, one row each: issue number, the goal it names, a one-line summary of its lines (how many lines, which principles, the requirement IDs named), a recommended ruling (accept, fixed in a named goal, or later) and the reason; part B is owner or console. Rows are sorted by goal then number, and by issue number.
3. Recommended rulings use a fixed vocabulary: ACCEPT (the choice stands as built; the owner's confirm is the record), FIX IN <goal slug> (named by its slug, which exists or is proposed), or LATER (one-line reason). A recommendation is never silent: each row carries a checked fact (the goal merged in the named pull request, its run state if not merged, what the merged code or page now does, whether a later goal fixed it) or says "not checked: <why>". A finding whose class label disagrees with its own text is flagged for reclassification, with the number (v110-console-records finding 5 says it is not a safety class and not a promise change). The PC rows are relayed and cut, so their rows say so and recommend asking the PC's operation session for the full text before the owner rules.
4. Scrub: no private name, address, path, session label or id. Every row is checked before it is written and the whole page after, through the tool's CLI only (`private.py scan --base origin/main`), plus a path-marker, tilde, address and URL-host grep; hits are reported to operation by kind only, never quoted. Session names are written as "the operation session" or "the console". A leak reader reads the final page before pr, and the scan must pass before pr.
5. Checks the build runs on the page: the part A group rows cover exactly the 33 finding numbers of the count page (a script lists each number once), part B has exactly 14 rows for the 14 issues, every row has one of the three rulings and a reason, the counts table equals the rows, sorting holds, no row repeats, no cell holds a private marker. The closing list gives, per recommended ruling, the finding numbers and issue numbers it would close, so operation can run finding-close once per ruling record.
6. Done line 4: the diff against origin/main is the page, the goal file and the plan file only (no code, no test, no requirement text); the package line is produced by goal.py at pr. pr only on operation's word; no history rewrite, no merge.

## Rules checked by name

BR-NO-CLOSE (nothing is closed or recorded here), BR-NO-HAND-RECORD (no record file is written by hand), BR-PRIVATE (the scan through the tool's CLI, hits by kind), BR-FROZEN-TOUCHES (only the declared page), BR-EVIDENCE (every recommendation carries a checked fact or says it did not check).

## Open for the owner

None. Taste decided at the gate: one dated page with GROUP rows (the same question across stages is ruled once, covering all its finding numbers).

## Review record

Plan gate and red team: recorded through the tool; see the run record.
