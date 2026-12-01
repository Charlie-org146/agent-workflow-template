# the hourly email and the page email look like the approved example, in full: a plain-text body that reads on a phone, and an attached HTML file with real tables

- Slug: hourly-email-match-example
- Review: one
- Touches: skills/workflow-monitoring, docs/wiki/spec-BOARD.md, skills/workflow-docs/scripts/spec_data.tsv, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv, skills/workflow-health/scripts/mail.py, dev/local, docs/wiki/How-to-use-Monitoring.md
- ETA: 500 active minutes (estimate 399m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. The hourly email reproduces the example's structure in full: - every section, in the example's order, under its emoji heading (🔥 CRITICAL PATH, ⚠️ NEEDS YOU, 🔗 WHAT BLOCKS WHAT, 📋 TASKS, 🎯 GOALS, ✅ MERGED TODAY, ❓ UNKNOWN RIGHT NOW, plus any other section the example has); - each table with the example's columns in the example's order (for example NEEDS YOU: 🔥, Decision, Repo, Blocks, Waiting; TASKS: 🔥, Task, What it is, Repo, Goals, Progress, Blocked by, Blocks, Status; GOALS: St, Goal — what it does, Repo, Machine · worker, Step, Progress, ETA, Blocked by; MERGED: PR, Goal — what it does, Repo); - the 🔥 ranking rule, the progress bars, and the marks (≈ for estimates, ❓ for unknown).
2. The page email reproduces the example's page format the same way (its field table: Goal, Task, Repo, Waiting, Blocks, Reminder; its options table; its marks), with a plain-text body and the same HTML attachment.
3. Each email's body is plain text: the example's sections, emoji headings and marks, readable on a phone, with any table too wide for a phone simplified to one line per row. The full HTML version, with real tables exactly as the example, is attached as an .html file.
4. Content comes only from the data the emails already gather. No new data source, recipient, timing or hold rule changes, and the private-name scan and hold run on both the body and the attached HTML file before sending.
5. A structure file in the repo lists only the section headings, table columns and marks (no example content). A red-first toy renders fixture data into the body and the attachment and checks every heading, column and mark against that file, in order. A local check, not in CI, also compares the structure file against the private example copy and fails on any difference. The PR notes list only the structure changes made, never the example's content.
6. BOARD-4 in docs/wiki/spec-BOARD.md is replaced by the new wording below, byte for byte, with its spec_data.tsv hash row, on your approval record.
7. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

template v1.1.0 · hourly and page emails · match the approved example: the hourly email and the page email now look like the example the owner approved, a plain-text body that reads on a phone plus an attached HTML file with real tables, with the same private-name scan and hold on both (hourly-email-match-example).

STRUCTURE CHANGES ONLY (no example content here or anywhere in this PR; `templates/structure.txt` holds headings, columns and marks):
- The hourly email's sections are now, in order: 📊 headline with the Mac line, 🔥 CRITICAL PATH, ⚠️ NEEDS YOU, 🔗 WHAT BLOCKS WHAT, 📋 TASKS, 🎯 GOALS, ✅ MERGED TODAY, ❓ UNKNOWN RIGHT NOW, then the five sections the owner ruled in (C1041) after those, in the ruled order: 🗣️ TODAY YOU ASKED FOR, ⏰ MISSED AND SLIPPED, 🗓️ LATER (v1.2.0), 🚧 NO TASK NUMBER YET, 📦 RELEASES AND COMING UP (their emoji are mine), then the footer. The old Slipped past ETA, Waiting on you, Goals, Releases and Coming up headings are gone; their data lives in the sections above.
- Tables: NEEDS YOU (rank, decision, repo, blocks, waiting), TASKS and LATER (rank, task, what it is, repo, goals, progress, blocked by, blocks, status), GOALS (status, goal and what it does, repo, machine and worker, step, progress, ETA, blocked by), MERGED (PR, goal and what it does, repo). The page email: a field table (goal, task, repo, waiting, blocks, reminder) and an options table (number, option, recommended mark). The body is plain text, one entry per row, at most 60 display columns (an emoji counts 2); the full tables are the attached `hourly-email.html` / `page-email.html`.
- Marks: status 🟢 🟡 🔴 ⏸️ ⏳ ✅ 🅿️, a 10-block ▓/░ bar, 🔥 rank, ≈ (inferred: an ETA or a pull request found only by text search), ❓ (unknown or not found), a dash for a cell with no source. The 🔥 rank: first the chain behind an item (the tasks that wait on it through the whole chain, plus the goals still to finish behind them), then whether a late item (a goal past its ETA) sits behind it, a task's own Priority line overriding; needs-you rows take the chain of the task of the goal they name, ties in the order they came; the wait time is not an input for a task and is left out of the hash. The page's Waiting is the time since it was first paged and its Blocks the chain behind its task. Cells that print a dash in practice: Waiting of a needs-you row, Blocks of a need that names no goal of the plan, a goal's Blocked by, a goal's machine when its run record has none, a bar when the check-in has no step count.
- A template footer sentence of the page was reworded (neither version is quoted here); the page footer also carries the question id on its own line, which replies use.
- The page's subject no longer carries the question id; the body does.

SEND PATH (protected): `mail.py` gains an optional trailing `attachment` argument; callers without it are byte for byte unchanged (tested). SMTP: multipart/mixed with the text, the HTML part and the attached file, tested with a stand-in SMTP. Cloudflare: an `attachments` JSON field (filename, type, base64 content): the posted SHAPE is tested only and is UNVERIFIED against the real API; until the first real Cloudflare send is checked, hourly and page mail on Cloudflare may stop (SMTP, the live route, is unaffected). A failed attachment send is refused (never unknown), posts once with the attachment, is never retried without it and never becomes a body-only mail. Scan and hold: five units (subject, body, the HTML part, the attachment, the attachment as a reader sees it) plus leak() on all of them, before anything is staged; a compose error holds with the class name only; the bare page carries no attachment. The page's compose and send moved to the new page_send.py (page.py is 19,326 bytes, smaller than before). Recipient: still mail.env's DIGEST_TO only. Hash: the hourly hash is taken over the model's data fields, with every clock-derived value left out (an absolute ETA stays, so an ETA edit re-sends; a time left or a waiting time does not); an ETA-passed mark and the midnight roll-over of merged-today may re-send once; the first send after this lands is a full mail.

REWRITTEN ASSERTS (same checks, new strings; the count of `check(` calls in each toy before and after, one of them the definition: hourly 47 to 53, page 105 to 107, templates 40 to 45, notify 18 to 18, mailbox 15 to 15; the per-toy lists below count only the described checks, so their totals are smaller by the same amounts). The nothing-changed subject, the hourly subject and the page subject are asserted exactly, as before. The machine/pool assert was replaced by "the machine line appears once under the headline and the check-in's pool text nowhere else" because the approved structure carries a Mac line. Old to new:
test-email-hourly: 41 before, 47 after; 7 reworded or replaced.
  - the email lists goals, tasks, what waits, what slipped, releases, coming up and merged, in the check-in's orde  ->  the email lists the headline, critical path, needs you, what blocks what, tasks, goals, merged and unknown, in
  - progress, ETA, task counts and merged pull requests are named  ->  progress bars, ETA, task goal counts and merged pull requests are named
  - a goal past its ETA is under Slipped  ->  a goal past its ETA is named under Missed and slipped
  - tasks are grouped under the release of their task file, with their goals; none is No release  ->  the checked-in tasks are grouped under the release of their task file, with their goals; the coming-up lines f
  - machine and pool lines are left out  ->  the merged section lists the pull request merged later first
  - the merged list is cut at 30 lines  ->  the merged list is cut at 30 rows
  - the Merged section lists the pull request merged later first  ->  the merged section lists the pull request merged later first
test-email-page: 101 before, 103 after; 3 reworded or replaced.
  - the question comes before the background and the type line names the session  ->  the background comes before the question, then the options, then the type line, which names the session
  - the subject names the goal and the question id  ->  the subject names the repo and the goal, and the body carries the question id
  - a long background is cut to 5 lines ending in ...  ->  a long background is cut to 5 lines ending in …
test-email-templates: 39 before, 44 after; 6 reworded or replaced.
  - a v1.2.0 task is listed under its own heading  ->  a v1.2.0 task is listed under its own Later section, after the v1.1.0 tasks
  - DONE4 the Goals table shows each goal's task; a goal with none shows the dash  ->  DONE4 the goals table shows each goal's repo, machine and worker, a dash where there is none
  - each goal row's detail line names task, repo, machine and worker within 60 columns  ->  each goal row's second line names repo, machine and worker within 60 columns
  - DONE6 today's own ask is listed; a relayed row, a delegated row, an approval and an older day's ask are not  ->  DONE6 today's own ask is read; a relayed row, a delegated row, an approval and an older day's ask are not
  - DONE6 owner records with no ask today say none today  ->  DONE6 owner records with no ask today read as none today
  - DONE7 a refused word in Today you asked for sends nothing but the bare line, names the place not the word, and  ->  DONE7 a refused word in the goals section sends nothing but the bare line, names the place not the word, and s
test-mailbox: 13 before, 13 after; 0 reworded or replaced.

ROWS: seven existing rows' grep strings follow the reworded asserts (each has an approved-row line written by row_approval.py); five new rows hourly-email-match-example:1 to :5, each seen red on a broken copy. The board spec's email wording line (BOARD-4, done line 6) is its own commit after docs-viewer merged; the generated viewer page and the rank fix came after it, which history keeps (nothing was rewritten).

CHANGED BEHAVIOUR: the releases line of the Releases section prints the task's ETA text again, as before this change (a countdown prints as counting down, so the hash stays clock-free); merged today keeps its old rule, today's local day or since the last email; a task line carrying a note in brackets is read as a task, not as raw text; a staged page whose attachment is present but invalid answers stop and sends nothing. each task's goal detail lines print again under it in the Releases section; a queued task shows the held-or-queued mark, a planned one the planned mark. the attached HTML writes the same more rows as the body, the critical path, tree, unknown, no-task and per-release lists are cut at 40, and an attachment over 256 KB is cut at a row boundary. needs-you items past the 12th say how many more there are, the hourly hash covers the uncut lists, and a cut attachment ends in balanced tags. Known and kept from the old design: an absolute ETA clock time of a waiting goal is part of the hash.

LATER ROUNDS: the lists above are the first rewrite. The console's checks (C1074, C1083, C1089, C1091 to C1105) then restored several asserts to main's strength or stronger and added cases; each is in the approved diffs of the toys. Every list that is cut now says how many more (needs-you items, asks of the day, coming up, release tasks and releases, a task's Blocks cell, done names, the names under ≈ and ❓, goals, merged pull requests, later tasks), in the body and in the attachment; the hourly hash covers the uncut lists; a goal whose run record names another task than the task file that lists it is named under Unknown right now; a very long unbroken word no longer stalls the compose.

NOT VERIFIABLE HERE (BR-VERIFY-BY-HAND): done lines 1, 2 and 5 rest on structure.txt transcribed from the owner's private example, compared only by `dev/local/check-example-structure.py <path to the private copy>` (positions and counts only; not in CI, no path stored). Run against the draft of the format, it reports every heading, column, field and the status, bar and rank marks equal and one mark (≈) not in that draft; ≈ comes from the done line. The owner runs it against the filled example, and checks the first real SMTP send and the first real Cloudflare send.

PLAN: sources of the plan reads, plan sha 4d4ab2625 at head 1099cea9f: CEO af33b8cf31207cb38, design af810c3749e302be7, eng a79d88fcfe76a2634, red-team a200a699f951540ce and a8ca7b1dd38a87728.
