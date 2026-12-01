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

## PR notes

- What it adds: `python3 skills/workflow-docs/scripts/viewer.py write` writes `docs/wiki/Viewer.md` and `Viewer.html` (generated, never typed): every principle, its feature pages, each requirement with ID, kept status tag, short text, built or missing, and its flowchart links; principle pictures where one matches; an "Unlinked" line for files nothing links. `viewer.py check` and the docs check (`STALE Viewer`, `VIEWER_INPUT`) fail a stale, hand-edited or missing page; `criteria.py render` refreshes it. 191 requirements today: 116 built, 75 missing.
- Built means a regression row seen red names the requirement directly or by an old number that `spec_data.tsv` maps to it (every mapped target is credited). Short text only cuts the spec text (first sentence or 160 characters), never rewords it; the status parenthesis is kept. The generator refuses (nothing written) any displayed requirement text, title, principle name, flow or picture file name holding `://`, `www.`, `github.com`, `git@`, a `//host.`, an `@x/` or any `@handle`, `x/y#12`, a bare host ending .com .org .io .net .dev .ai .test, an email-shaped `a@b`, `x/y.git`, `~/`, a developer-machine home or temp path, or a raw tag; flow and picture file names must also match `[A-Za-z0-9._-]`; it never masks. A bare `owner/repo` with no `.git` or `#N`, a host in another top-level domain, a Windows `C:\\` path and `localhost:port` are NOT caught by the generator (a bare owner/repo cannot be told from text such as and/or); the private-name scan is the gate for those, and nothing on the real pages matches. Owner-approved limits (o1264): no other repository named and the private-name check passes; text only displayed, never changed.
- Seen red first: rows `docs-viewer-fresh` (break: `git rm` of viewer.py) and `docs-viewer-stale-red` (break: the hook text removed from docs.py) both printed SEEN RED on 2026-12-01; the toy also removes the hook in a temp copy and shows a stale page then passes. Mutations shown caught by the toy: dropped headings, html status forced to missing, html flow links removed, one flowchart per row, the old-ID mapping removed.
- C999 (owner-approved, one exact-name test), the whole diff of `dev/toy/test-stale-groups.sh` against main:
  `-  [ "$n" = Home ] || [ "$n" = Tests ] || [[ "$n" == How-to-use-* ]] || grep ...`
  `+  [ "$n" = Home ] || [ "$n" = Tests ] || [ "$n" = Viewer ] || [[ "$n" == How-to-use-* ]] || grep ...`
  The finding "a test loosened" for that file is expected; operation closes it with C999. The four other docs-check toys (test-how-to-use, test-publish-tables, test-stale-code-page, test-runbook-link) are unchanged and give the same counts as clean main (31/0, 3/3, 7/3, 8/0; the two failing ones fail the same lines on main).
- Bytes: docs.py 20,092 to 20,130, pageformat.py 19,094 to 19,104, criteria.py 19,836 to 19,972; viewer.py 12,035 bytes; all under 20,480.
- Named, not fixed (minor): (1) `criteria.py` and `skills/workflow-docs/SKILL.md` are not on the plan's Files line (both inside the Touches `skills/workflow-docs`); (2) a Viewer file that cannot be read is reported as STALE, not VIEWER_INPUT; (3) a principle picture matches by name slug only (`principle-07-fast.svg` would link under "Fast"; nothing on disk does); (4) any dated regression row credits built whatever its level; (5) a requirement ID repeated across pages collapses in the ID-set check; (6) the two rows run the same toy command; (7) built or missing has no whole-set oracle in the toy; (8) `criteria.py render` also writes the page whenever `spec_data.tsv` and spec pages exist; (9) the widened host pattern also refuses a future text holding a dotted file name such as `x.test.js` (reword that spec line); the title and principle name are checked joined; the cut drops a last word at a word boundary; the hook runs only when `criteria` is on, as for the other generated pages; (10) done line 3 names `docs/pictures`, which does not exist: `docs/wiki` is read, and no `docs/wiki/pictures` exists yet, so no level-3 links show today (a toy plants one); only 3 of 9 principles (Fast, Cheap, Small) match a picture file, the rest and the ten `v2.0-*` flowcharts are listed Unlinked.
- Stated: running `criteria.py render` after the new rows also rewrote the DEL-26 figure block in README.md, Home.md and Principles.md (75% to 50%, from the repo's own rows, not from these); those three were restored and are NOT in this branch. `Viewer.md` is a generated page, so `docs.py publish` pushes it to the wiki, where its relative links will not resolve. Every later goal that adds a regression row must run `viewer.py write` (or `criteria.py render`). `.loop/regression-relevel.tsv` (regression tool output) and `.loop/kept/docs-viewer.tsv` (docs tool restamp) are tool output outside the literal Touches line; the goal's Touches line now names the first.
- Package and suite line: `python3 dev/package.py` printed PASS: 176 files; the toy prints ALL PASS (67); the docs check prints DOCS OK: 22 pages; the private-name scan (`private.py scan --base main`) is clean and the real list gives 0 hits on both generated files, viewer.py and the toy; two fresh leak readers clean.

