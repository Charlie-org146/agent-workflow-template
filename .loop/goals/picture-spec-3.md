# the picture capability has its own feature page, under principle 8, with its requirements and priority

- Slug: picture-spec-3
- Review: one
- Touches: skills/workflow-docs/scripts/spec.py, dev/toy/test-spec.py, .loop/regression.tsv, README.md, .loop/system-map.tsv, docs/wiki/system-design-by-principle.svg, docs/wiki/system-design-by-feature.svg, docs/wiki/How-to-use-Pictures.md, docs/wiki/spec-PIC.md, skills/workflow-docs/scripts/spec_data.tsv, docs/wiki/Home.md, dev/toy/approved-row-changes.tsv
- ETA: 410 active minutes (estimate 325m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. A new feature page, Pictures, under principle 8 of the template (as you chose in C797 and C824), states the picture rule as its requirements, each marked must, should or later.
2. The page describes what each of the three levels shows, in general words, and names no other repository, no file, no link and no private content; a scan of the page proves it.
3. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

The picture rule (what every picture must do), verbatim from the owner-approved page (C819):

1. Level 1 shows the whole system: its principles as regions, the features inside each, their boundaries, and the data that crosses them.
2. Level 2, one per principle: the features that support it, how each one serves it, and their boundaries.
3. Level 3, one per feature: its problem and success metrics, then its flow, with the parts as boxes, the data named on the arrows and no file or code names. Every requirement sits on the part it governs, grouped (ID, a short label, and the count), coloured functional or non-functional, built or missing (missing drawn red dashed). Each setting appears by name with its value. The flow comes first; the requirements must not drown it.
4. Every requirement's exact text is findable on the picture, in a strip or legend, and a check proves that every ID on the feature's page is on the picture, with none missing and none invented.
5. Short text (a few words a box), colours by kind with a legend, and anything not in the spec drawn grey as context.
6. Each component box carries one short, concrete example where one exists, taken from the spec or the repo's own data and never invented; where none exists, the box shows none. On the template's page this is stated in general words only. (C829)
7. Every picture draws a clear wall around what it is about (the system, the principle or the feature). Things outside it may appear only outside the wall, few and small, and only where they cross it: what comes in and what goes out. (C830)

- Reference pictures are kept outside this repo; the page describes the levels only.
- The page's wording is reviewed wording: it comes to the owner before merge.
- A new spec page docs/wiki/spec-PIC.md with IDs PIC-1 to PIC-7, spec_data.tsv rows and one Home.md row; no principle list changes.
- Replaces picture-spec-2 (its approved promise named PIC-1 to PIC-5; TD3399).

## PR notes

Adds the Pictures feature page (docs/wiki/spec-PIC.md), under principle 8, with PIC-1 to PIC-7 taken from the seven-point picture rule (PIC-1 to PIC-4 marked must; PIC-5, PIC-6 and PIC-7 should; "later" defined, unused). The approval line other pages carry under the Principle line is left out on purpose until the owner approves the wording. The page's wording, the must/should split and the hand-written lines below come to the owner before merge.

Cap change (owner C832, approved C833, amended C841; tests under C834 as amended by C844): spec.py's per-principle page cap goes from 5 to 6 and its message takes the number from the cap ("at most %d"). dev/toy/test-spec.py replaces the old sixth-page check with two checks over an explicit principle map: 14 pages (six under one principle, one under each of the other eight, every floor met) pass clean, and 15 pages (seven under one principle) give SPEC_PRINCIPLE_CAP naming "at most 6"; the repo page count check goes from 34 to 35. Rows spec-pages-listed and spec-sections-and-cap in .loop/regression.tsv changed in fields 3 (the command: spec-pages-listed 34 to 35; spec-sections-and-cap one cap grep became the 6th-passes grep and the 7th-refused grep), 5 (the red date, written by regression.py red --break at the old cap of 5: both rows SEEN RED on 2026-11-30) and 6 (the criterion prose); no other row or field changed. A fresh NOT LOOSENED reader (a05f0356c9eb2100e, a git worktree copy, no network, head f3ff12674) answered VERDICT: NOT LOOSENED. The floor rows in spec_data.tsv are untouched (35 pages and 191 IDs meet them).

Touches: the goal header says "not declared"; the files were added under TD3400 to TD3405 and the consoles' rulings: docs/wiki/spec-PIC.md, skills/workflow-docs/scripts/spec_data.tsv (page row and seven id rows), docs/wiki/Home.md, README.md, .loop/system-map.tsv (two box rows), the two system-design SVGs, skills/workflow-docs/scripts/spec.py, dev/toy/test-spec.py and .loop/regression.tsv. The Home by-principle and by-feature lists and both SVGs are sysmap.py's generated output. The Home and README `#### Pictures` heading and seven rows are hand-written in BOARD's form with no words beyond the PIC texts and the heading: restating lines required by home-by-principle and DOC-23. No how-to page and no How-to line: a dry run in a git worktree copy gave "DOCS OK: 22 pages" and "OK: 9 principles, 35 spec pages" without them (an earlier claim that DOC-23 needs one was wrong).

Plan reads: the counted plan reads were on plan sha e8b78f087aac8706734cc72899162be27ef956e1, head c4458594982d (CEO, design, eng and two red-team passes, all pass), plus the tool's red-team brief ("NO BREAKS"); reads on six older plan shas found the gaps the plan now covers and do not count. Review at head f3ff12674: two fresh readers, both pass.

Done line 2's scan, run on the page after the last build commit (the page has not changed since): `grep -nEi "https?://|www\.|[A-Za-z0-9_-]+\.(md|py|sh|tsv|json|yml|yaml|svg|txt)\b|/[A-Za-z0-9_.-]+/|~|\bC[0-9]{3}\b|\bTD[0-9]+\b|agent-workflow|github" docs/wiki/spec-PIC.md` printed nothing (exit 1, no match); `python3 skills/workflow-delivery/scripts/private.py scan --base c4458594982d` printed "Private-name scan: 8 patterns from ~/.workflow-loop/private-names, clean."

Package line: `python3 dev/package.py --static` printed "PASS: 167 files, the static rules hold" (static part only); the 11 local-only rows run in the qa lane (cover.py lane); the rest of the suite (808 rows) is covered by L1 and runs on GitHub for this PR, so no PASS is claimed here for the full suite. Leak readers (a79f912335028f885 and a1a560e54f4722f33): the diff and messages are clean; hits only in commit author metadata and in the README rows' links to the project's own public wiki (the same link form README already holds 257 times). The toy's stale comment "34 pages, 181 IDs" and the 34 in two docstrings are cosmetic and stay.

Run state Touches also lists docs/wiki/How-to-use-Pictures.md (added, then dropped by the plan; goal.py touches cannot remove); .loop/kept/picture-spec-3.tsv and the goal file are loop bookkeeping.
