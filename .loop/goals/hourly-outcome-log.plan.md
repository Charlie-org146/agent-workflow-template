# hourly-outcome-log: plan

Design: `.loop/goals/hourly-outcome-log.design.md`, approach A (a helper inside hourly.py, no new package file), with the operation's two builder answers (below). Nothing in hourly's files is built until PR #6034 (hourly-email-match-example) merges: after it merges the build step re-reads `hourly.py` and re-lists the exits before any edit.

Files: skills/workflow-monitoring/scripts/hourly.py, dev/toy/test-hourly-outcome.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 420
Gates: none
Classes: private data (the new line is written beside the private-name scan's own output: it holds constants only, never a name, address, subject, text or path, so the scan itself is untouched)

## Rulings written in (operation, TD3532 relay)

1. "The tick log" is a NEW file `hourly-ticks.log` in the loop folder (`lb.loop_dir(root)`, beside `hourly.json`), not launchd's `tick.log`.
2. A send killed after it took its claim (`result == "unknown"`) is logged under its own code `SEND_UNKNOWN`, never as sent: the log may not claim a send it cannot prove. Its outcome word is `failed` (the four outcome words are frozen by done line 1; "unproven" is the nearest of them). hourly.py's own state still treats `unknown` as sent for its guards, unchanged.

## What was checked in the code (read, not run, at head eaa968d7b)

- `skills/workflow-monitoring/scripts/hourly.py` (17,566 bytes) has `tick(root, text, test, now)` with eight `return 0` exits at lines 182, 191, 202, 205, 207, 234, 238 and 272, a `HELD` constant at line 24 and a command line `hourly.py tick --root R --now T --test-mail-env F` (line ~276) that `dev/toy/test-email-hourly.py` already drives with a local stub mail service.
- `page.py` (20,469 bytes, 11 bytes under the line) calls `hourly.tick` in its slow pass inside a try/except; it is not edited.
- `lb.loop_dir(root)` (live_board.py line 73) returns `<git common dir>/loop`, the folder `hourly.json` already lives in.
- `page.one` returns `RESULT stop | sent | budget | stuck | ok` and hourly.py adds `unknown` and `timeout`; a held line is itself sent after the private scan or a template refusal swaps the body for `HELD`.
- `regression.py add ID --level L --command C --goal SLUG:N --describe TEXT` adds a row; `regression.py red ID --break CMD` records seen-red; the row shape is in `.loop/regression.tsv`, and `.loop/regression-relevel.tsv` carries one entry per row.

## Build order (each test seen red first)

1. Toy first, on today's code: `dev/toy/test-hourly-outcome.py`, copied in shape from `test-email-hourly.py` (a throwaway git repo, a made-up mail.env, a local stub mail service on 127.0.0.1, its own HOME, `hourly.py tick` through its command line; never the real mail.env, flow file or ledger). One case per outcome and code below; all fail on today's code because no line is written. Rows are added with `regression.py add` and each is seen red with `regression.py red`. No toy or row commit before the console's record (rule 7).
2. After #6034 merges: re-read `hourly.py`, list the exits again, then add `_log(folder, outcome, code)` (about 15 lines) and one call at each exit. The line is `<UTC time as %Y-%m-%dT%H:%M:%SZ> hourly <outcome> <CODE>`, opened `O_WRONLY|O_APPEND|O_CREAT` mode 0600 and written in one `os.write`; any OSError is swallowed. The time comes from the same `now` the tick uses (a toy sets it).
3. Codes are constants from one table in hourly.py. A send result passes through a whitelist (`ok`, `sent`, `budget`, `stop`, `stuck`, `timeout`, `unknown`) and anything else becomes `OTHER`; the free text of `result` is never copied.
4. Size check: hourly.py stays under 19,000 bytes (the pods-size guard) and `page.py` stays byte-identical to main (a toy hashes it).

## Outcome table (the build uses exactly this)

| exit | outcome | code |
|---|---|---|
| line 182: notify off | quiet | QUIET_OFF |
| line 182: no "Coming up" in the check-in | quiet | QUIET_NO_CHECKIN |
| line 191: no usable mail.env | held | HELD_NO_MAIL_ENV |
| line 202: ledger unreadable | held | HELD_LEDGER_UNREADABLE |
| line 205: this hour already sent | quiet | QUIET_ALREADY_SENT |
| line 207: key already in the ledger | quiet | QUIET_LEDGER_HAS_HOUR |
| line 207: failed twice this hour | quiet | QUIET_RETRIES_DONE |
| line 234: bare held line also refused | held | HELD_BARE_REFUSED |
| line 238: stage folder not private | held | HELD_STAGE_FOLDER |
| line 272 after a send, result ok, full email | sent | SENT_OK |
| line 272, result ok, "Nothing changed" email | sent | SENT_UNCHANGED |
| line 272, result `sent` (another machine sent it) | sent | SENT_ELSEWHERE |
| line 272, the held line was the email and it went | held | HELD_PRIVATE_NAME or HELD_TEMPLATE (whichever swapped the body) |
| line 272, result `unknown` | failed | SEND_UNKNOWN |
| line 272, any other result | failed | SEND_ERROR_<STOP\|BUDGET\|STUCK\|TIMEOUT\|OTHER> |

## Tests, one per done line (a regression row seen failing before and passing after)

- Done line 1 (`hourly-outcome-line`): each outcome above leaves exactly one line of the form given; running a tick twice in one hour leaves two lines (quiet, then quiet), never zero or three; no field but the four.
- Done line 2 (`hourly-outcome-module`): the helper is in hourly.py; `page.py` hashes equal main's; no new file under skills/.
- Done line 3 (`hourly-outcome-all-four`, `hourly-outcome-no-names`): all four outcomes drive a line, red on today's code; a planted fake name in the subject and a goal name, a fake address in mail.env and a path in the check-in never appear in the file (a byte search of the whole file for each planted string).
- Done line 4 (`hourly-outcome-unchanged`): the staged email's subject, body, the mail ledger and `hourly.json` are byte-equal with and without the helper (the toy runs the same tick on today's hourly.py from git and on the new one).
- Done line 5: the package check and the suite line; `package-rows-tracked` stays as on main.

## What could break

- A missed exit (a later edit adds a `return 0`): the toy walks every table row, and a toy case greps hourly.py that every `return` in `tick` is preceded by a `_log` call.
- #6034 renumbers or adds exits: the plan's line numbers are the head read now; the build lists the exits again.
- Disk full or a read-only loop folder: the swallowed OSError keeps the email going; one toy case makes the file a directory.
- A reason code written with a free word could carry a name: not possible, every code is a table constant and the result is whitelisted.

## Out of scope

The email's content, timing, recipient and hold rules; page.py; the schedule's `tick.log`; rotating or pruning `hourly-ticks.log` (it grows one short line an hour, about 60 bytes); reading the log back anywhere.
