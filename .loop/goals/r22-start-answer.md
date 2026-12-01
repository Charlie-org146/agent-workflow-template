# while R22 is on, a console record citing R22 can answer a start review, and every use is listed for the owner

- Slug: r22-start-answer
- Review: one
- Touches: skills/workflow-delivery/scripts/start_answer.py, skills/workflow-monitoring, dev/toy, .loop/regression.tsv
- ETA: 510 active minutes (estimate 407m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. judge() accepts a record of kind DELEGATED-R22 for a start review with safety items ONLY while R22 is on, where on means the latest owner-typed record (--from owner, typed by you in the operation-mac session) of "start overnight mode" or "end overnight mode" is the start one; a switch typed only to the console does not count, so you type each switch in operation-mac as well; the console record must cite R22 and carry the exact start form.
2. Each use is appended to a ledger file (goal, code, record, time), and the check-in lists every R22 start since the owner's last typed line.
3. When R22 is off, the old refusals hold exactly; toys show both cases, red first.
4. Nothing else changes: relayed records still never answer, and no check is switched off.
5. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- Security code (the start review's safety items). While R22 is on, a delegated console record `approve start SLUG CODE[ except N,N] via R22` answers a start review that has safety items. R22 is on only while the LAST switch is the owner's own strict start row (who exactly what `sessions.py owner-words --from owner` writes, no ":" and not "operation-top...", words exactly "start overnight mode"); ANY later row that mentions "overnight mode" (a relayed `--from top` end included) and any later line that is not a 5-field row ends it, and the grant is read again after the mark is pushed (an answer is refused if the owner ended R22 meanwhile). With R22 off, or for any record that is not exactly the delegated R22 form, every refusal is today's, byte for byte (the toy compares); relayed records never answer (done line 4's reading, agreed with operation: a plain `--from top` record, a delegated record without the marker, any record while R22 is off).
- The marker sits AFTER the form, so the four existing START_ANSWER filters (auto.py, levels_gate.py, review.py, deployments.py) hide the row from every other consumer unchanged; the R22 path also requires strict words (no form feed, vertical tab or other control character, one space before `via R22`).
- Closes an existing forgery path: `auto.add_owner_words` refused nothing, so a tab or newline in `--ids` (or in LOOP_OPERATION_SESSION) wrote forged rows (the toy shows two rows written by one call before the fix). It now refuses a control character ([\x00-\x1f\x7f\x85  ]) in the ids and in the env session name, and a session name containing ":" or starting "operation-top", with "Nothing was written"; owner text stays JSON-escaped and legal, and the tool's own delegated writes are unchanged.
- Every use goes to <git common dir>/loop/r22-starts.tsv (goal, code, record, approved/total, time; fields validated before the mark is pushed; one line per use; an unreadable ledger refuses). The check-in (new skills/workflow-monitoring/scripts/r22_lines.py, one call in checkin.py) prints "R22 ON since ...", the literal "since the owner's last typed line" list (done line 2), a separate "this ON period and the last 24 hours" list (so a dawn end switch or a later owner line does not hide a night), "R22 use missing from the ledger" for a run record that carries the answer but has no line, "R22 ledger unreadable" and "R22 lines unavailable".
- A pure move, named: `forms`, `message` and `owner_row` moved unchanged from start_answer.py into start_rows.py for the byte cap (start_answer.py is now 19,598 bytes; it re-exports owner_row for task_start.py).
- Files beside the goal's Touches line (operation added the first three to the run state): skills/workflow-delivery/scripts/r22.py, skills/workflow-delivery/scripts/start_rows.py, .loop/regression-relevel.tsv; the regression tool also wrote .loop/regression-risk.tsv (two rows with risk security).
- Toys (red first on today's code, green after): dev/toy/test-r22-judge.py (7 checks failed on today's judge(): every R22-on answer case) and dev/toy/test-r22-checkin.py (15 failed: the forged rows were written, the modules were missing); regression rows r22-judge and r22-checkin were each seen red through `regression.py red`. test-one-review-start.py, test-task-start.py and test-owner-words.sh pass unchanged.
- Stated limits (named, not fixed): the switch has no expiry (the ON line keeps it visible); any non-worker session can write a `--from owner` row (existing; R22 does not widen what that session could already do with a plain `approve start` answer, and the ledger, the run record and the check-in lines are the control); `layers.relay` screens `--from top` text for safety-class words, so a goal slug containing one cannot have its R22 record written (fails closed); the cmd_start wiring (the recheck and the ledger call) is covered by r22.record's toy and by reading, not by an end-to-end toy through a full goal repo; the twin switch() in r22.py and r22_lines.py is checked by one table of rows run through both.
