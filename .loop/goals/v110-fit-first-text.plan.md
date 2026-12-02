# Plan: v110-fit-first-text

Source text: the owner-approved draft v110-fit-first-text-DRAFT-2026-12-02.md (the owner's Documents folder) (sha256 4ad199a344296217261e346871c7c03c4f013cea23b56c46a66f85d092dc4f62, approved as C1480). Done lines 1 to 4 only; the optional principle-1 block is not approved and nothing in this plan touches docs/wiki/Principles.md.

Files: docs/wiki/spec-FIT.md, docs/wiki/spec-BOARD.md, skills/workflow-docs/scripts/spec_data.tsv, docs/wiki/Home.md, docs/wiki/system-design-by-principle.svg, docs/wiki/Viewer.md, docs/wiki/Viewer.html, docs/wiki/system-design-by-feature.svg, .loop/system-map.tsv, README.md, docs/wiki/How-to-use-Documentation.md
Lines: 190
Gates: none
Classes: none

## Steps

Order matters: edit every spec page first, hash last, never edit a spec page after hashing.

0. Touches: operation-mac approves adding .loop/system-map.tsv, README.md, docs/wiki/system-design-by-feature.svg and docs/wiki/How-to-use-Documentation.md; then one `goal.py touches --add ... --why ...` call each (a `Goal: v110-fit-first-text touches` commit) before any build step. No build step runs before that.
1. Verify the draft sha256 equals the one above. Copy draft lines 37 to 142 ("# Fit:" through the last Revisions bullet) to docs/wiki/spec-FIT.md with sed on line numbers, never by retyping; byte compare with the same range.
2. docs/wiki/spec-BOARD.md: add BOARD-6 (draft line 147) after BOARD-4 and before the "Non-functional requirements" heading (not after BOARD-5); the metric row (line 150) at the end of the metrics table; the test row (line 153) at the end of the tests table.
3. skills/workflow-docs/scripts/spec_data.tsv, by hand (no script writes it): `page spec-FIT.md 2 <sha256>`, `id FIT-1` to `id FIT-8` for spec-FIT.md, `id BOARD-6` for spec-BOARD.md, and the new sha on the spec-BOARD.md page row. Hashes are `shasum -a 256` of the final raw bytes. Floors are minimums and stay.
4. .loop/system-map.tsv (needs Touches added through the tool): a `spec-FIT` box in both systems, then `python3 skills/workflow-docs/scripts/sysmap.py write` (regenerates both SVGs and Home's map block).
5. Home.md and README.md: add the Fit requirement rows (FIT-1 to FIT-8) under principle 2 and the BOARD-6 row in the Board group, in the format of the neighbouring rows (the check DOC-23 names the missing ones). These tables have no generator.
6. `python3 skills/workflow-docs/scripts/viewer.py write` (Viewer.md, Viewer.html). Then `render.py blocks`/`/workflow-docs render` only if the docs check names a stale block; keep only changes that come from the new rows.
7. docs/wiki/How-to-use-Documentation.md: the check reports it stale once spec_data.tsv is committed. Refresh it with the smallest edit that clears the staleness (it is in Touches after step 0), then rerun the check on a real scratch `git worktree add`.
8. Run the real steps first in a scratch `git worktree add` or fresh clone outside the repo (never cp -R: it keeps the real gitdir), compare, then do them in the worktree.

## Verify

- spec-FIT.md equals draft lines 37 to 142 byte for byte.
- git diff of spec-BOARD.md: exactly the three additions, BOARD-6 inside the functional section.
- Done line 3 means no other requirement's text, ID or Reviewed status changes. Computed totals (Viewer 191 to 200, adoption and confidence figures) are allowed; diff everything else.
- git diff --stat shows docs/wiki/Principles.md unchanged and no PRIN-1 text; restore any figure-line change in Principles.md that does not come from the new rows.
- Diff of SVGs and Home against main keeps only the new box and flow lines (marks can differ by machine).
- Each Home and README row's cells equal the spec line they quote; the new `#### Fit` group sits under principle 2, the by-feature box label is `Fit`.
- The docs check passes; run it with DOCS_FIGURES=1 where gh works, else name the figures check as unchecked. The scan of the diff is clean.

## Risks

- The draft's typed "Today" figures (191 requirements, 99 not measured) go stale on merge (Viewer reads 200). The approved text stays as is; later builds replace them.
- The page then reads BOARD-1 to 4, 6, then 5; the tool accepts it.
- The commit scan can stop a commit; the draft was read and has no flagged word, and the goal text and this plan avoid it.
- No code, toy or regression row is added.
