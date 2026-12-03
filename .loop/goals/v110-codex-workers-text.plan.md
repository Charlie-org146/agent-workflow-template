# Plan: v110-codex-workers-text (revision 2)

Files: docs/wiki/spec-CDX.md, skills/workflow-docs/scripts/spec_data.tsv, docs/wiki/Home.md, README.md, .loop/system-map.tsv, docs/wiki/Viewer.md, docs/wiki/Viewer.html, docs/wiki/system-design-by-principle.svg, docs/wiki/system-design-by-feature.svg
Lines: 200
Gates: none
Classes: none

## Steps
1. Write docs/wiki/spec-CDX.md as the byte slice of the approved draft, lines 13 to 96 (trailing blank removed); check its sha256 is db75db5d05069865c2971f1fc562983e185d7b52a4b58acf37a1380d73e964c9. Never retype it; no console numbers; the page's Revisions line stays as written.
2. spec_data.tsv: add `page spec-CDX.md 4 <that sha256>` and `id CDX-1` to `id CDX-6` rows in the file's existing order. Floor rows are minimums and are not edited.
3. Surfaces, in the order a scratch run proved reaches DOCS OK (36 pages, 197 ids, nothing outside Touches):
   a. .loop/system-map.tsv (an input, by hand): two box rows, `box by-principle spec-CDX` and `box by-feature spec-CDX The checks` (the group of MEANS and COST).
   b. README.md and docs/wiki/Home.md: a hand-written "#### Codex workers" requirements table in each, copying the form of the earlier Pictures commit (47e8b12d0), and the by-principle 4 Cheap line; the text of each row is the page's own requirement text.
   c. `sysmap.py write`, then `viewer.py write` (regenerates the two SVGs, Viewer.md and Viewer.html).
   d. `docs.py check` must print DOCS OK.
   Do NOT run `criteria.py render`, `render.py blocks`, or the regression.tsv / routines.tsv rewrites that `docs.py audit` or `wiki.py prepare` print: they touch Principles.md and unrelated rows outside Touches, and those findings already exist on main.
4. Checks: spec-CDX.md is byte-equal to the draft lines 13-96 (cmp against the Documents draft slice, not only the registry row) and sha256 db75db5d...; the diff touches only files in Touches (subset check); `docs.py check` prints DOCS OK; every changed line outside spec-CDX.md and the registry mentions CDX or is generated layout from it (diff check); no dev/toy file, regression row or .loop/config.json changed; MEANS-2, PACK-2 and R10 lines identical to main.
5. Fill `## Verify by hand` (open the page; compare the hash; run docs.py check).
Not in this goal: no code, toy or regression row (the build is a later goal frozen from this text); no .loop/config.json change (codex_repos, codex_floor, claude_only_steps arrive with the build); no other repository's pages; no Codex on any private repository. Merge order: after Fit and principle1 (README/Home overlap); a conflict there is regenerated, not hand-merged.

Notes: the approved Revisions line (draft line 96) carries the owner's own console reference and is inside the approved bytes, so it stays exactly as written; I add no console number anywhere else. Page wording ("not approved", "my") is the owner's and is not changed. The Settings bullets (not a table) are the approved form, flagged to operation, not edited.
