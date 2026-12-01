# Plan: docs-viewer

Files: skills/workflow-docs/scripts/viewer.py, skills/workflow-docs/scripts/docs.py, skills/workflow-docs/scripts/pageformat.py, dev/toy/test-viewer.py, docs/wiki/Viewer.md, docs/wiki/Viewer.html, .loop/regression.tsv
Lines: 260
Gates: package suite, the viewer toy, the docs check, private-name scan
Classes: none

Design: the recorded idea step (generator, check, toy), nothing else added.

## URGENT, outside this plan

None.

## Done lines (frozen, from the goal file)

(1) One command writes docs/wiki/Viewer.md and a matching generated HTML file: every principle, then each of its feature pages with each requirement's ID, short text and built or missing, and links to that page's level-3 picture and flowchart where one exists. (2) The docs check treats Viewer.md as generated: a stale Viewer.md fails, a toy shows it, red first. (3) Nothing is typed by hand: built only from the spec pages, spec_data.tsv, the regression rows and the pictures; a toy with a changed requirement text shows it in the next run. (4) No other repository named; passes the private-name check. (5) Package and suite line.

Owner-approved limits (C985/o1264): the page and its HTML name no other repository and pass the private-name check before commit; the page only displays existing requirement text from the spec pages, generated, never typed by hand; no requirement wording changes.

## Implementation

1. `skills/workflow-docs/scripts/viewer.py` (new, about 150 lines, stdlib only, under 19,000 bytes). Commands: `viewer.py write` writes `docs/wiki/Viewer.md` and `docs/wiki/Viewer.html` (both from one in-memory model, atomic temp file then `os.replace`); `viewer.py check` rebuilds in memory and prints one finding per stale file, `STALE Viewer: <file> line <n> is <got>, a fresh render has <want>. Fix: python3 skills/workflow-docs/scripts/viewer.py write`, exit 2 (the format `render.generated` uses for Tests). `viewer.build(root)` returns the two texts.
2. Inputs (read only, all existing): `docs/wiki/spec-*.md` (the `Principle: <n> <name>` line, the title line, requirement bullets `- **ID** (state) text` under "Functional requirements" and "Non-functional requirements"); `spec_data.tsv` (the `page` rows give each page's principle and the principle order; retired ids are skipped); `.loop/regression.tsv` (field 4 `goal` and field 5 `seen_red` decide BUILT); `docs/wiki/principle-*.svg` (the level-3 picture of a principle: the file whose number matches; where two files share a number, both are linked in file-name order) and `docs/wiki/flows/<ID>.svg` (the flowchart of a requirement; linked only when the file exists). Links are relative paths inside this repository, never a URL to another repository. An ID with no flowchart shows no link; a principle with no picture shows none.
3. Layout (one section per principle, in principle order): `## <n>. <principle name>`, its picture links, then for each feature page under it (by spec page title, in file-name order) `### <title>` and a table `| ID | Requirement | Status | Flowchart |` with one row per requirement: the ID, the SHORT text, `built` or `missing`, the flowchart link or an empty cell. SHORT text is the existing requirement text cut at its first full stop or at 160 characters, whichever is first, with `...` appended only when cut; it is a prefix of the spec text, never reworded (toy: the displayed text is a prefix of the spec text for every requirement). The top of the page says in one paragraph how built and missing are decided and that the page is generated (a marker line `<!-- workflow-docs viewer: generated, do not edit -->`). HTML: the same model as a plain `<table>` per page, escaped text, no script, no external resource, a `<title>`; the file starts with the same marker as a comment.
4. BUILT rule: a requirement is `built` when at least one row in `.loop/regression.tsv` names its ID in the `goal` field (exact token match, comma or space separated) and has a `seen_red` date; otherwise `missing`. The rule is stated on the page, derived from the rows, never typed per requirement. A requirement whose spec state is "Retired" is skipped.
5. The hook (done line 2): `Viewer` is added to `pageformat.GENERATED` (so `docs.py` neither asks for a map row nor reports it as unmapped, the way it treats Tests) and the existing generated-pages call in `docs.py` (the `render.generated` line) also calls `viewer.check`, loaded by `importlib` beside the file as the sibling scripts are. `docs.py` (20,092 bytes) and `pageformat.py` (19,094 bytes) are over the 19,000 rule and may not end larger: the build measures both with `wc -c`; each edit replaces text of at least its own length or moves a whole existing function into `viewer.py`'s neighbour out first; if neither fits, the build stops and asks operation (no trimming of text, Touches never widened).
6. Generated files are committed: `docs/wiki/Viewer.md` and `docs/wiki/Viewer.html` come from `viewer.py write` (never typed), then `viewer.py check` prints nothing. Other docs checks that read every wiki page (page format, freshness, hash rows, the docs map) treat Viewer by `GENERATED`; the build runs the docs check and the package suite and lists anything else that flags Viewer in the PR notes, fixing it only inside the frozen Touches.
7. Toy `dev/toy/test-viewer.py` (Python; `# reads:` header; temp git dir copy of the pages it needs, temp HOME, `LOOP_PRIVATE_NAMES=/dev/null`, never the live tree): (a) RED FIRST on today's code: `viewer.py` is absent and the docs check passes a missing or hand-typed Viewer.md; the toy FAILS there (seen red per done line 2); (b) write then check passes and a second write is byte-identical; (c) a stale Viewer.md (one char changed) and a stale Viewer.html each fail with `STALE Viewer`; (d) a changed requirement text in a spec page shows in the next `write` (done line 3), and a hand-typed line in Viewer.md fails the check; (e) every displayed short text is a prefix of its spec text and no ID line is dropped (count of IDs equals the count in the spec pages); (f) a requirement with a regression row with `seen_red` is `built`, one without is `missing`, and removing the row flips it; (g) links: a flowchart link exists exactly when the svg exists and every linked path exists; no `http` link at all and no name of another repository in either file; (h) the generated text passes `private.py`'s check with a private-name list that holds a planted name (planting the name in a spec page fails the check: negative control); (i) the HTML has no `<script`, no external resource, and is escaped (a requirement with `<` and `&` renders escaped). Each case's red/green line is kept.
8. Rows in `.loop/regression.tsv`: `docs-viewer-fresh` (the toy; exit status kept, stderr apart) and `docs-viewer-stale-red` (done line 2's break through `regression.py red --break`: the edit that removes the `viewer.check` call). Rows only added; each under 400 characters.

## Rules checked by name in the build

BR-NO-HAND: no text of Viewer.md or Viewer.html is typed; only the generator writes them. BR-NO-REWORD: requirement text is only displayed. BR-ONE-REPO: no other repository is named in either file. BR-FROZEN-TOUCHES: only the frozen Touches are edited. BR-BYTES: no touched script ends larger than its cap; no text is trimmed.

## Obligations

The toy never writes the live tree. Commits are authored Charlie. Nothing is pushed except by `goal.py pr`. The PR notes name: how built is decided, the hook edits and their byte counts, and any other check that flagged Viewer.

## Open for the owner

None. Taste decided: BUILT is read from the regression rows (a requirement with a seen-red row), the one source that already says a thing is checked.

## Review record

Plan gate and red team: recorded through the tool; see the run record.
