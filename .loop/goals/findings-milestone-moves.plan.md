# Plan: findings-milestone-moves

Files: docs/findings-milestone-moves-2026-12-01.md, docs/v110-open-issues-batch-2026-12-01.md, docs/findings-count-2026-12-01.md
Lines: 320
Gates: private-name hooks on the staged files and the message before every commit, the branch scan after; every outward write is run by the operation session, dry run first, never by this goal
Classes: none (docs only; the issue, milestone and close writes are the operation's, not this goal's commits)

## Scope
Done line 1: the 20 LATER findings are carried to the v1.2.0 list by name with their one-line reasons, and each open v1.1.0 issue is moved or closed with its why. Done line 2 is read as the owner ruled it (owner record o1284, to be quoted in the PR notes): "met when every open finding and every open v1.1.0 issue is named with its why". So the v1.1.0 milestone is not empty at the end: the pages name every finding and issue that stays open, with its why. No code and no test change (done line 3). Done line 4: the package line (step 8). Nothing is pushed to GitHub by this goal except goal.py pr.

## Inputs (read-only)
1. The rulings page docs/findings-rulings-batch-2026-12-01.md on the findings-rulings branch (head ea1492489d64, page sha b0cd639341eb), read in place; its LATER reasons do not change when its owner column lands.
2. The 20 findings, goal and number: production gate A10 (finding 10), A12 (14), A13 (16); quick GitHub tests A14 (4), A15 (7), A17 (16); spec-in-2 A18 (7, 14, 22), A19 (9, 16, 24), A20 (11, 18), A21 (31, 35), A22 (26), A23 (33), A24 (37), A25 (2). A5 (codex toy flow, finding 10) is carved out and stays open. A14 and A17 are marked "confirm, then fixed by #5965"; A23 is marked "test loosened: rule before v1.2.0".
3. The open findings that stay open, by name with their why from the records: A5, A1 to A3, A7, A8 and the two PC findings (P1, P2).
4. The 34 open issues on milestone v1.1.0 (gh, read-only, re-read before the page is written and again after the moves) and the owner's rulings on them: the 6 deferred red-team issues ruled ACCEPT (#5860, #5863, #5877, #5881, #5886, #5887; owner record o1282) are closed on merge; the 8 HOLD issues (#5861, #5862, #5864, #5865, #5866, #5869, #5874, #5875) stay on v1.1.0 marked "held: owner rules after merge"; of the other 20 (owner record o1283, "as recommended"): 3 stay (KEEP: #5895, #5893, #5883), 2 close (#5898, fixed by #6025; #5876, owner record o807), 15 move (#5903, #5901, #5900, #5899, #5897, #5892, #5890, #5885, #5884, #5882, #5879, #5878, #5873, #5868, #5867).
5. The count page as on main (sha f90932653aaa) and the finding reader it names (outcomes.findings).

## Steps
1. Build docs/findings-milestone-moves-2026-12-01.md (the v1.2.0 list page): the header line naming release, task and goal with the ids in brackets (the owner-facing form); the issue body for the ONE list issue, the 20 findings by goal and number with their reasons (A5 absent; A14, A17, A23 flagged as above); the 15 moved issues by number and title; the open findings and the issues that stay on v1.1.0 each with its why; the cited rulings-page sha; the owner's line-2 word o1284 quoted. The page records the list issue's number and exact text AFTER it is filed (written in by a later commit).
2. Self-check by script: all 20 findings present once, A5 absent, every number checked against the rulings page; the 15 + 6 + 2 + 8 + 3 = 34 issue sets match the live milestone read; no path, private name or session id (grep and hook).
3. The operation files the ONE list issue: mailbox.py finding "v1.2.0 list: the 20 LATER v1.1.0 findings" --feature Other --found C1124 --text <the body> --owner-words o1282 (dry run first); then milestone.py new v1.2.0 (no-op if it exists) and milestone.py move <issue#> v1.2.0 for it. This goal pastes each command before it runs and runs none of them.
4. The operation runs milestone.py move <n> v1.2.0 for each of the 15 moved issues (dry run, then --live), one issue at a time with a re-read of the live milestones after each batch; a failure partway is reported with the gh error before any retry.
5. The 8 closes ride the PR body, in the goal file's PR notes, one line each: "Closes #N (…, o1282)" for the 6 ACCEPT issues, "Closes #5898 (fixed by #6025, o1283)" and "Closes #5876 (o807, o1283)"; nothing is closed by hand and no comment is posted by hand.
6. After the writes, re-read the live milestones (gh, read-only) and record in the list page: v1.1.0 holds only the 8 HOLD and 3 KEEP issues (the 8 closes land on merge), v1.2.0 holds the moved issues and the list issue.
7. Regenerate docs/findings-count-2026-12-01.md from the outcomes.findings read, with the hand scrub stated on the page and the page labelled "not a tool record": no generator is written (no code); the scrub is the same one the findings-count goal used (text cut at a word at 140 characters, session names replaced, withheld rows counted), described on the page; the page says plainly which findings stay open and why (A5, A1 to A3, A7, A8, P1, P2).
8. Done line 4: the package line (the package gate's own line, as the tool prints it at the head); a pass is claimed only from the full GitHub run at the head. Review, qa and ship through the tool at the size and depth it prints; goal.py pr only on the operation's word.

## Out of scope
Closing findings (the operation's finding-close), changing the milestone or mailbox tools, any code or test change, writing a generator for the count page, the owner column of the rulings page.

## Risks
The v1.1.0 milestone may gain or lose issues between reading and the moves; the page and commands are rebuilt from a fresh read just before the writes. The finding reader still reports the findings that stay open; the count page says so plainly. The mailbox tool cuts titles at 90 characters and builds the body itself (a "Found by" line), so the page records the exact filed text after filing rather than before.
