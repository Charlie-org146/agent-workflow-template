# one generated page in the template shows every principle, feature, requirement and picture in one place

- Slug: docs-viewer
- Review: one
- Touches: docs/wiki, skills/workflow-docs, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv
- ETA: 510 active minutes (estimate 407m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. One command writes docs/wiki/Viewer.md (and a matching generated HTML file): every principle, then each of its feature pages with each requirement's ID, short text and built or missing, and links to that page's level-3 picture and flowchart where one exists.
2. The docs check treats Viewer.md like the other generated pages: a stale Viewer.md fails, and a toy shows that, red first.
3. Nothing is typed by hand: the page is built only from the spec pages, spec_data.tsv, the regression rows and docs/pictures; a toy with a changed requirement text shows it in the next run.
4. It names no other repository and passes the private-name check.
5. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
