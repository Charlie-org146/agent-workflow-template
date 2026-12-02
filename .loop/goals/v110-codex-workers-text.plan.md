# Plan: v110-codex-workers-text (revision 1)

Files: docs/wiki/spec-CDX.md, skills/workflow-docs/scripts/spec_data.tsv, docs/wiki/Home.md, README.md, .loop/system-map.tsv, docs/wiki/Viewer.md, docs/wiki/Viewer.html, docs/wiki/system-design-by-principle.svg, docs/wiki/system-design-by-feature.svg
Lines: 200
Gates: none
Classes: none

## Steps
1. Write docs/wiki/spec-CDX.md as the byte slice of the approved draft, lines 13 to 96 (trailing blank removed); check its sha256 is db75db5d05069865c2971f1fc562983e185d7b52a4b58acf37a1380d73e964c9. Never retype it; no console numbers; the page's Revisions line stays as written.
2. spec_data.tsv: add `page spec-CDX.md 4 <that sha256>` and `id CDX-1` to `id CDX-6` rows in the file's existing order. Floor rows are minimums and are not edited.
3. Regenerate the surfaces with the docs tooling (docs.py audit, then wiki.py prepare as it prints): README.md, Home.md (4 Cheap line, requirement rows), .loop/system-map.tsv (by-principle and by-feature boxes), Viewer.md, Viewer.html, the two SVGs. No hand edits to generated text.
4. Checks: sha256 of spec-CDX.md unchanged; `docs.py check` prints DOCS OK; every changed line outside spec-CDX.md and the registry mentions CDX or is generated layout from it (diff check); no dev/toy file, regression row or .loop/config.json changed; MEANS-2, PACK-2 and R10 lines identical to main.
5. Fill `## Verify by hand` (open the page; compare the hash; run docs.py check).
Not in this goal: no code, toy or regression row (the build is a later goal frozen from this text); no .loop/config.json change (codex_repos, codex_floor, claude_only_steps arrive with the build); no other repository's pages; no Codex on any private repository. Merge order: after Fit and principle1 (README/Home overlap); a conflict there is regenerated, not hand-merged.
