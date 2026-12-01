# Plan: findings-count

One dated report page, docs/findings-count-2026-12-01.md, listing every open finding and every open v1.1.0 milestone issue. No code and no test change.

0. Precondition: the goal's Touches line names the page (a worker can't declare it; operation-mac does). Until then nothing is written to docs/.
1. Mac findings: for every goal record's decisions file in the loop runs folder, call the tool's own finding reader (outcomes.findings) and keep the open ones. Expect: the count equals the 31 read in the survey unless a finding closed meanwhile; each row has goal, number, class (the finding's first class) and one line (its question text, whitespace collapsed, cut at 140 characters and ended at a word).
2. PC findings: filled byte for byte from the list operation-mac relays from the PC (goal, number, class, one line, scrubbed). Until it arrives the section reads "not readable from this machine; awaiting the PC's list" and the goal does not run pr.
3. Issues: `gh api` milestone v1.1.0 (number 35), open issues only, one row each: number, class (its labels, or "none"), title as the one line. Expect: the count equals the milestone's open_issues at read time; the "v1.1.0 dry run" milestone has none.
4. Scrub: no private name, address or path. Every text passes `private.py scan` before commit, and a path-marker grep (absolute home path, tilde path, drafts folder name) and an address grep (email, URL host of a private repo) return 0; hits are reported by kind only, never quoted. A row that trips is cut or replaced by a plain phrase ("withheld: private name"), never copied.
5. Page shape: a header (date, how read, counts), three tables, sorted by goal then number and by issue number; no code, no test, no other file. Expect `git diff --name-only origin/main...HEAD` equals the page, the goal and plan files, and the tool's own run-record file.
6. Done line 4, the package line, is produced by goal.py's pr step.

Files: docs/findings-count-2026-12-01.md
Lines: 150
Gates: none
Classes: none
