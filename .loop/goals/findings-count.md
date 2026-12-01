# Write one page listing every open finding on both machines and every open v1.1.0 milestone issue

- Slug: findings-count
- Review: one
- Task: 29
- Touches: docs/findings-count-2026-12-01.md
- ETA: 400 active minutes (estimate 319m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. A page in the repo lists every open finding in every goal record on both machines (the Mac and PC ledgers) and every open v1.1.0 milestone issue: goal or issue, number, class and one-line text.
2. The page names no private name, address or path, and passes the private-name check before commit.
3. The goal changes no code and no test.
4. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- What it adds: one dated page, docs/findings-count-2026-12-01.md, listing every open finding in the goal records on both machines and every open v1.1.0 milestone issue, each with goal or issue, number, class and a one-line text. No code and no test change.
- Counts: 31 open findings on the Mac, 2 open findings on the PC, 34 open v1.1.0 issues, 0 rows withheld by the checks.
- Source of the PC list: it came by message from the PC's operation session on 2026-12-01 (that session read its goal records the same way) and was cut by the same rule as the Mac rows; the two rows are on the owner's morning list.
- Scrub: every column of every row (goal, number, class, text) was checked before writing and the whole page after, with the private-name scan through the repo's own tool, which reports a clean result with no hit; two leak readers read the page, the goal files and the commit messages in full and found no leak. One task id inside one row's text was replaced by a plain phrase.
- Process: the first attempt's plan and review records were redone with tool-written records that name each reader, per the console's ruling.
- Named, not fixed (cosmetic): the two PC rows have no space before the ellipsis; the repeats line says "text" where "question" is more exact for two rows.

