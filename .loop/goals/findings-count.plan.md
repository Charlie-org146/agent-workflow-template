# Plan: findings-count

One dated report page, docs/findings-count-2026-12-01.md, listing every open finding and every open v1.1.0 milestone issue. No code and no test change.

0. Precondition (met): the goal's Touches line names the page (`docs/findings-count-2026-12-01.md`, declared by the operation session). Nothing is written outside that page.
1. Mac findings: for every goal record's decisions file in the loop runs folder, call the tool's own finding reader (outcomes.findings) and keep the open ones. Expect: the count equals the 31 read in the survey unless a finding closed meanwhile; each row has goal, number, class (the finding's first class) and one line (its question text, whitespace collapsed, cut at 140 characters and ended at a word).
2. PC findings: filled byte for byte from the list the operation session relays from the PC (goal, number, class, one line, scrubbed). Until it arrives the section reads "not readable from this machine; awaiting the PC's list" and the goal does not run pr.
3. Issues: `gh api` milestone v1.1.0 (number 35), open issues only, one row each: number, class (its labels, or "none"), title as the one line. Expect: the count equals the milestone's open_issues at read time; the "v1.1.0 dry run" milestone has none.
4. Scrub (covers every column of every row): the private-name scan (`private.py` patterns from the real list) and a path-marker grep (absolute home path, tilde path, drafts folder name) and an address grep (email, URL host of a private repo) run on EVERY column of EVERY row, the goal slug, the number, the class and the one-line text, for the Mac rows, the PC rows (relayed text copied unchanged, scrubbed the same way) and the issue rows (number, labels, title), and run on each row BEFORE it is written and again on the WHOLE page after it is written. A row that trips is cut or replaced by a plain phrase ("withheld: private name"), never copied, and every withheld row is counted in the header table's "Rows withheld by the checks" line. Hits are reported to the operation session by kind only, never quoted. `private.py scan` (the repo's own gate) must pass before pr; a leak reader reads the FINAL page before pr, because it goes public.
5. Page shape: a header (date, how read, counts), three tables, sorted by goal then number and by issue number; no code, no test, no other file. Expect `git diff --name-only origin/main...HEAD` equals the page, the goal and plan files, and the tool's own run-record file.
6. Done line 4, the package line, is produced by goal.py's pr step.

Files: docs/findings-count-2026-12-01.md
Lines: 150
Gates: none
Classes: none
