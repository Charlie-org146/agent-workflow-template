# Plan: r22-start-answer, while R22 is on a console record citing R22 answers a start review, every use is listed

Files: skills/workflow-delivery/scripts/start_answer.py, skills/workflow-delivery/scripts/r22.py, skills/workflow-monitoring/scripts/checkin.py, dev/toy/test-r22-start.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 150
Gates: package suite, the R22 toy, private-name scan
Classes: security and sandbox settings (the start review's safety items)

## Facts

- judge() in start_answer.py (20,434 of 20,480 bytes) refuses a delegated record (`who` starting "operation-top:delegated:") and, with safety items, any relayed record (`who` starting "operation-top"). A delegated record's `who` also starts with "operation-top", so the second refusal covers it too.
- owner-words.tsv rows are `oN, stamp, who, json(words), ids`. `sessions.py owner-words --from owner` writes `who = LOOP_OPERATION_SESSION or "operation"` (auto.add_owner_words); `--from top` writes "operation-top" (or the delegated form with --delegated TDn --doc2 rN); `--from peer` is refused by layers.relay and never written.
- The check-in (checkin.py, 20,297 bytes) already has a "Delegated approvals (DOC-2, since the last check-in)" section and a Rules section from console_rules.

## Change

1. New module r22.py (workflow-delivery/scripts) holding the whole gate: `unwrap(who, words)` (a delegated `who` and words starting exactly "R22: " give the rest of the words and True), `switch_on(path)` (reads the owner-words.tsv judge already reads; R22 is on only when the LAST row whose `who` equals `LOOP_OPERATION_SESSION or "operation"` (what `--from owner` writes) and whose words, trimmed, lowercased, spaces collapsed and one trailing "." removed, equal "start overnight mode" or "end overnight mode" is the start one; it returns the row's time, or None for off; an unreadable file, a candidate row that does not parse, no such row, or any other `who` is off), `admit(...)` (R22 on, the record later than both the start switch and the review message, only "approve", the exact form), `ledger(...)` (append goal, code, record, time to <git common dir>/loop/r22-starts.tsv before the answer is accepted; skip a line already there for the same goal and record; refuse when it cannot be written) and `lines(...)` for the check-in.
2. start_answer.py: `owner_row` moves unchanged into r22.py and is re-exported (task_start.py calls start_answer.owner_row), freeing the bytes; judge() gets a few lines: unwrap the words, let an R22 record past the two delegated and relayed refusals only when `admit` says so, and write the ledger last.
3. checkin.py: one line adds the section "R22 starts (since the owner's last typed line)" listing ledger lines later than the latest `--from owner` row of any words, loaded from workflow-delivery by path (no static import of another skill), within the 183 bytes left.
4. A toy, dev/toy/test-r22-start.py, in its own temp repo with GIT_DIR and GIT_COMMON_DIR cleared (never the real owner-words.tsv): R22 off: an R22 record, a relayed record and a delegated record without the prefix all refuse with today's messages; R22 on (a start switch typed as the owner): the R22 record answers, and one ledger line and one check-in line appear; an end switch after it turns it off again; and the fail-closed cases. Red first on today's judge(). Regression rows.

## Build rules

- BR-SWITCH-EXACT: a switch row counts only when its `who` is exactly what `--from owner` writes (`LOOP_OPERATION_SESSION` or "operation") and its words are exactly one of the two forms; `--from top`, delegated, peer-looking and any unknown `who` never count; the last such row decides; any parse doubt is off.
- BR-SAME-FILE: the switch is read from the same owner-words.tsv judge() reads (next to the runs folder in the git common dir), never a path from the environment or the working directory.
- BR-R22-FORM: the record's `who` starts with "operation-top:delegated:", its words are exactly "R22: " plus today's approve form (with the "except" tail as today); "reject" is not widened; its time is later than the start switch row and than the review message.
- BR-OFF-HOLDS: with R22 off, or no switch row, every current refusal holds exactly (same text, same code); a relayed `--from top` record never answers with safety items, switch on or off; a delegated record without the prefix is refused as today.
- BR-LEDGER-FIRST: the ledger line is written before the answer is accepted; a write failure refuses; a repeated try with the same record adds no second line.
- BR-CHECKIN-LIST: the check-in lists every R22 start since the owner's last typed line (any words), in order.
- BR-CAP-BYTES: start_answer.py stays under 20,480 (a pure move of owner_row), checkin.py under 20,480.
- BR-NO-REAL-FILES: the toys read and write only their own temp repo; no secrets, mail.env or flow file.

Protected classes: this is security code (the start review's safety items); the change only widens one gate under the owner's own typed switch and lists every use; the recipient, the private-name scan, secrets and BOARD-4 are not touched.
