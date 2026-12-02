# template v1.1.0 · fit-first tasks · text goal: one new feature page, "Fit" (FIT), under principle 2 Sensed, plus one Board line, in exactly the words of the owner-approved draft (C1480). Not in this goal: no code, toy or regression row (the builds are later goals); no pages of other repos; no change to principles, or to any other spec page.

- Slug: v110-fit-first-text
- Review: one
- Touches: docs/wiki/spec-FIT.md, docs/wiki/spec-BOARD.md, skills/workflow-docs/scripts/spec_data.tsv, docs/wiki/Home.md, docs/wiki/system-design-by-principle.svg, docs/wiki/Viewer.md, docs/wiki/Viewer.html, .loop/system-map.tsv, README.md, docs/wiki/system-design-by-feature.svg, docs/wiki/How-to-use-Documentation.md, .loop/kept/v110-fit-first-text.tsv
- ETA: 350 active minutes (estimate 279m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. docs/wiki/spec-FIT.md exists with exactly the text above, from "# Fit:" through the Revisions list.
2. docs/wiki/spec-BOARD.md gains exactly the BOARD-6 requirement, metric row and test row above; no other BOARD line changes.
3. No other requirement's words, numbering or status change anywhere.
4. The docs check passes, and the pages it regenerates follow.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- (a) Done line 3 has no scripted check; it is verified by the console's word-for-word compare of the whole diff, passed at 1276bdf06, plus the review's scripted requirement compare (only FIT-1 to FIT-8 and BOARD-6 are new).
- (b) Line 4's figures result as run: the docs check prints DOCS OK (22 pages); with DOCS_FIGURES=1 it shows three Confidence-figure STALE lines (README, Home, Principles), identical on origin/main and not caused by this change.
- (c) The kept stamp covers How-to-use-Documentation and Principles, which did not change.
- (d) The typed 191 and 99 figures in the Fit page go stale on merge (the Viewer reads 200); the approved text is unchanged.
- (e) r3-task-files: unproven in the record; SEEN RED on 2026-12-02 (dry, regression.py red with a break making task_record.covers return none); its seen_red date goes in by a later goal allowed to touch rows (follow-up v110-fit-first-text-other-2).
- (f) scripts-no-hang: red on main, run 46798406592 at 00a06a491 (DEL-10 guard; email_model.py starts processes without the guard); not caused by this change; follow-up v110-fit-first-text-other-3.
