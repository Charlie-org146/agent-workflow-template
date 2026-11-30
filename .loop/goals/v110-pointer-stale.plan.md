# Plan: v110-pointer-stale

Goal: docs.py check stops naming pointer pages STALE (done lines in `.loop/goals/v110-pointer-stale.md`).

Files: skills/workflow-docs/scripts/docs.py, dev/toy/test-pointer-stale.py, .loop/regression.tsv

Lines: 60
Gates: none
Classes: none

1. In `docs.py` `problems()` (the `for page, paths in sorted(rows.items())` loop, ~line 173), compute `pointers = set(spec.pointers(root))` once before it; before the `git rev-list`/STALE work, `if page in pointers: continue` after the MISSING and UNWRITTEN checks. Spec pages are not in `spec.pointers`, so they still go STALE.
2. Add `dev/toy/test-pointer-stale.py`: in a temp clone with its own HOME, build a spec page, a pointer page (SPEC_POINTER_SHAPE) pointing at it, both mapped in docs.tsv, then commit a change on their mapped paths. Assert: pointer page not named STALE (line 1), spec page named STALE (line 2). Print PASS lines.
3. Red-first: run the toy against the unchanged docs.py (line 1 red, line 2 PASS), then after the change (both PASS). Record both outputs.
4. Append one row to `.loop/regression.tsv` (appends only) running the toy and grepping its PASS lines.
5. Keep docs.py under its 20480-byte cap (now 19645; the change is 2 lines); if over, move nothing, report.
6. Toy guards: assert `spec.pointers(root)` lists the pointer page stem (else line 1 can never go red); the pointer page has a link so it is not UNWRITTEN; the spec page is not a pointer; build the spec data fixture per spec.py `pointer()` (lines 44-84); set HOME to the temp dir; add the `# windows: ok` and `# reads:` headers like test-stale-own.py. Regression row: 8 tab columns, goal `v110-pointer-stale:1`, `python3 dev/toy/test-pointer-stale.py` with grep -qF 'PASS: ...'.
