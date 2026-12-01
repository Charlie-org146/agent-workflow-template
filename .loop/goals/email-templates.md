# Task 26 (owner C905, first priority): the hourly email shows the full picture from one template file per email; every planned task, what it is, its goals and status; each goal with its task, repo, machine and worker; what blocks what

- Slug: email-templates
- Review: one
- Touches: .loop/plan.md, .loop/tasks, skills/workflow-monitoring, skills/workflow-delivery, docs/wiki, dev/toy, .loop/regression.tsv, skills/workflow-regression/scripts/proctree.py, .loop/regression-relevel.tsv
- ETA: 1075 active minutes (estimate 857m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Each email has one template file, `templates/hourly.txt` and `templates/page.txt`, and the email's layout lives only there; a toy that edits a section heading in the template sees it in the next rendered email with no code change.
2. Given a toy repo whose plan lists five tasks, two with task files and three without, then the hourly email's Tasks section lists all five in plan order with name, what-it-is, goals done of planned and status; a task with no goals shows "not started", never "not tracked". Seen red on today's hourly.py.
3. Given a task file line `- Depends on:` and `- Priority:`, then the email's Blocked by and Blocks columns, the 🔥 rank, the critical-path line and the what-blocks-what tree come from them; a toy with a two-deep chain shows both levels.
4. A goal records its task when frozen (`goal.py new --task`), and the Goals table shows it; a goal with none shows "(—)" and is listed under "no task number yet".
5. A status matched to a PR only by text search is marked ≈, one not found is marked ❓, and each kind is named in "Unknown right now"; a toy goal with a linked PR shows no mark.
6. "Today you asked for" lists the owner's asks from that day's owner records in the repo (the o-lines under .loop) only; never the console's private records file and never chat transcripts; a relayed message is not counted.
7. The email passes the private-name scan before it is sent; a toy with a refused word sends nothing and names the place, not the word.
8. The plan is in the repo as `.loop/plan.md`, written in this goal from the owner's approved v1.1.0 plan; the email reads nothing outside the repo except mail.env, and a toy with a plan only outside the repo shows its tasks as missing, never read.
9. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

Owner C905 approved task 26 as drafted (the owner's approved draft, sha256 baaf284d27ad3c6899167640d67c290a5e1de0757f0004dea5ad4eb011f63130), first priority, on the Mac (R5, TD3380).

B: HTML plus a plain part; BOARD-4's new wording and its spec hash row come back to the owner for approval BEFORE BOARD-4 changes (as C846). Until then the email stays plain text.

Items, concrete: (1) skills/workflow-monitoring/templates/hourly.txt and page.txt, the only home of each email's layout; (2) .loop/plan.md written from the owner's approved v1.1.0 plan (tasks 1-25 in plan order, each with name and what it gives); (3) `- Depends on:` and `- Priority:` task-file lines read by hourly.py; (4) goal.py new --task, recorded in the goal file and shown in the Goals table; (5) the ≈ and ❓ marks; (6) "Today you asked for" from the repo's o-lines only; (7) the private-name scan before every send; (8) a toy per done line, seen red first.

Not in it: send timing, the flood guard, the SMTP route, BOARD-4's text. Never read or print mail.env; no test mail without the owner's own words; never hand-write a run or record file (TD3467).

## PR notes

- `.loop/plan.md` is written from the owner's approved v1.1.0 plan r2 (C910, sha256 5f9ca8219a06). One task name in it was made generic (task 22 reads "A second repo adopts the template"), because the commit hook refused a private name in it.
- "Today you asked for" counts the owner's own rows of the day from the repo's own owner records, `<git common dir>/loop/owner-words.tsv`; relayed and delegated rows are not counted, and approval rows (approve, reject, `merge <number>`) are left out. That file is machine-local and not committed, so another machine shows "Today: unknown here", never an empty list.
- The marks ≈ and ❓ are given only to goals at or past the pr step with no pull request link of their own; the merged list is the one `gh pr list --state merged --limit 100` call per tick.
- `.loop/tasks` is read only. A task file that is a link out of the repo, not a regular file, or over 64 KB is reported as unreadable and never read (board_tasks.py).
- Each email's layout is in `templates/hourly.txt` and `templates/page.txt`. A problem in hourly.txt (missing file, unknown slot, omitted section) holds the email as the bare line and stores no hash, so a bad install holds the mail every hour; the flood guard is out of scope. A missing or broken page.txt is a safety net: the page sends today's page text unchanged, from a copy of the old layout kept in page_text.py (a second copy, named here, and a toy pins it equal to today's page).
- The private-name scan runs per section; the notice names the section (its slot), never the word. leak() still holds the whole email on a home path, token or secret value.
- The email stays plain text; option B (HTML) is held for the owner and BOARD-4's wording is unchanged. page.py is not edited (20,343 bytes).
- The goal's Touches also name the three proctree.py copies and `.loop/regression-relevel.tsv`. No GitHub-run PASS is claimed: the lane passed locally (AFFECTED 37/37) because the base's pull request workflow is not a reviewed text.
- A path in an earlier commit's notes was replaced (history is not rewritten).
- Plan-review sources, on plan sha d554cdb28 at head cfcb49170: CEO acf4f74c8fe5679b2 (pass), design a51f64e5bc2714bbb and eng ad8589bba8faa1ad6 (fix needed; each finding is a named build rule BR-* in the plan record, none a protected class), red-team 1 ad3a9b7896ed6567c and red-team 2 a6644a1132fde5219 (pass). Full-diff plan-review at head 2a6d63637: aa993cda1f10eff61 (pass).
- Safety class 'a test loosened or deleted' at ship (the `# windows: skip` header of the new toy dev/toy/test-email-templates.py) was auto-approved by deliver-first; the covering record is console C945 (C947 interim rule; C976).
