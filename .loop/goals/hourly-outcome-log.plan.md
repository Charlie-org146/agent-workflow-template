# hourly-outcome-log: plan

Design: `.loop/goals/hourly-outcome-log.design.md`, approach A (a helper inside hourly.py, no new package file), with the operation's two builder answers (below). Nothing in hourly's files is built until PR #6034 (hourly-email-match-example) merges: after it merges the build step re-reads `hourly.py` and re-lists the exits before any edit.

Files: skills/workflow-monitoring/scripts/hourly.py, dev/toy/test-hourly-outcome.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 480
Gates: none
Classes: private data (the new line is written beside the private-name scan's own output: it holds constants only, never a name, address, subject, text or path, so the scan itself is untouched)

## Rulings written in (operation, TD3532 relay)

1. "The tick log" is a NEW file `hourly-ticks.log` in the loop folder (`lb.loop_dir(root)`, beside `hourly.json`), not launchd's `tick.log`.
2. A send killed after it took its claim (`result == "unknown"`) is logged under its own code `SEND_UNKNOWN`, never as sent: the log may not claim a send it cannot prove. Its outcome word is `failed` (the four outcome words are frozen by done line 1; "unproven" is the nearest of them). hourly.py's own state still treats `unknown` as sent for its guards, unchanged.

## What was checked in the code (read, not run, at head eaa968d7b; four fresh readers re-checked the line numbers)

- `skills/workflow-monitoring/scripts/hourly.py` (17,566 bytes) has `tick(root, text, test, now)` with eight `return 0` exits (lines 182, 191, 202, 205, 207, 234, 238, 272). Line 182 holds two causes (notify off, no "Coming up"), line 207 two (key already in the ledger, failed twice). `HELD` is line 24; the command line is `hourly.py tick --root R --now T --test-mail-env F` (line ~276), already driven by `dev/toy/test-email-hourly.py` (a stub mail service with a settable status, its own HOME, `--now`, `--test-mail-env`; the loop folder of its temp repo is `<root>/.git/loop`).
- `page.py` (20,469 bytes) calls `hourly.tick` in its slow pass inside try/except (line 292), so a raising tick leaves no trace today; it is not edited.
- `tick` computes `folder = lb.loop_dir(root)` at line 184, after the first exit; `lb.loop_dir` runs `git rev-parse` (live_board.py:73).
- A held body is set at two places (template refusal, line ~215; private scan, line ~228) and both set `full = False`; so does the "Nothing changed" email (line ~220). `tick` keeps no record of which. `ok = result in ("ok","unknown")` (line ~254) makes hourly's own state treat `unknown` as sent.
- There is NO 19,000-byte guard: `dev/toy/test-package-headroom.py` says principle 5 retired it (o988). The only size line is the package check (scripts under 20,480 bytes), and `package-rows-tracked` counts shipped files.
- `regression.py add ID --level L --command C --goal SLUG:N --describe TEXT`, `regression.py red ID --break CMD` and `regression.py relevel` exist (regression.py usage text); `.loop/regression-relevel.tsv` is filled by that tool, never by hand.

## Changes from the four reads (plan review: ceo, design, engineering; red team one)

All four said revise; every blocker is fixed below. Design A stays (the helper lives in hourly.py, no new file), with ONE addition the readers forced: `tick` becomes a thin wrapper over the old body, so a run that raises still leaves its one line.

## Build order (each test seen red first)

1. Toy first, on today's code: `dev/toy/test-hourly-outcome.py`, shaped like `test-email-hourly.py` (throwaway git repo, made-up mail.env, local stub mail service on 127.0.0.1, own HOME; never the real mail.env, flow file or ledger). One case per table row and per extra case below; all red on today's code because no file is written. Rows via `regression.py add`, each seen red with `regression.py red`, and the relevel entries through `regression.py relevel`. No toy or row commit before the console's record (rule 7).
2. After #6034 merges: re-read hourly.py and list the exits again (the table below is keyed on cause, not line number).
3. `tick` is renamed `_tick(root, text, test, now, ran)` and a new `tick(root, text, test=None, now=None)` calls it: `ran` is a one-key dict; every exit of `_tick` is `return _end(ran, root, now, outcome, code)`; `_end` logs once (sets `ran["done"]`) and returns 0. If `_tick` raises anything (`BaseException`, so SystemExit and KeyboardInterrupt too), `tick` logs when `ran` has no `done`, then re-raises (page.py's try/except still swallows an Exception). The code is the precedence outcome from `ran["result"]` when the send already happened (an exception after the send, e.g. in page.update or the prune loop, never reads `failed TICK_EXCEPTION` for a mail that went), else `failed TICK_EXCEPTION`. Exactly one line per run, with these limits stated in a comment and the PR notes: a run killed from outside (SIGKILL, `os._exit`, the slow pass's timeout kill) cannot log, so the guarantee is "one line from every run that reaches an exit or an exception".
4. `_end`'s log write: the folder is found inside the helper (`lb.loop_dir(root)` in its own try, so the early exits need no earlier git call and no reordering of `page.clean_env`); `os.makedirs(folder, 0o700, exist_ok=True)`, then `os.open(path, O_WRONLY|O_APPEND|O_CREAT|O_NOFOLLOW|O_NONBLOCK, 0o600)`, `os.fstat` must be a regular file owned by this user with `st_nlink == 1` (a hard link to the ledger would pass the other checks), one `os.write` of the whole line, close; everything in `_end` (the time formatting and the code-table lookup included) sits inside the one swallowing try. The time is `time.gmtime(now)` from the tick's own `now` (never `time.time()` inside the helper).
5. Two local variables in `_tick`: `why` (set to HELD_TEMPLATE or HELD_PRIVATE_SCAN where the body is swapped for HELD) and `unchanged` (set where the "Nothing changed" body is built). Codes are constants in one table; a send result goes through the whitelist (`ok`, `sent`, `budget`, `stop`, `stuck`, `timeout`, `unknown`), anything else is `OTHER`; free text is never copied.
5b. Every place that swaps the body for HELD (template refusal, private scan, the bare retry) clears `unchanged`, so a "Nothing changed" body that the scan then refuses is `held HELD_PRIVATE_SCAN`, never SENT_UNCHANGED; the table's "send ok, Nothing changed" row applies only when the body was not swapped and the result is `ok` (result `sent` is SENT_ELSEWHERE whatever the body). `ran["result"]` is set right after the send.
6. Size: hourly.py must end under 20,480 bytes (the package line), budget +1,500 bytes; `page.py` stays byte-identical to main.
7. Before the edit, grep what reads the loop folder (`lb.load`, `graph.with_held`, any glob over it) and confirm none sees a new `hourly-ticks.log`; the build review records it.

## Outcome table (keyed on cause)

Precedence for the end of a send: the SEND RESULT wins first, then the body: a result other than ok/sent is failed (SEND_UNKNOWN for `unknown`, SEND_ERROR_<STOP|BUDGET|STUCK|TIMEOUT|OTHER> otherwise) even when the body was the held line; with result ok and a held body the outcome is `held` with `why`; with result `sent` (another machine's claim) it is `sent` SENT_ELSEWHERE, which only says another machine holds the claim.

| cause | outcome | code |
|---|---|---|
| notify off | quiet | QUIET_OFF |
| no "Coming up" in the check-in | quiet | QUIET_NO_CHECKIN |
| no usable mail.env | held | HELD_NO_MAIL_ENV |
| shared ledger unreadable | held | HELD_LEDGER_UNREADABLE |
| this hour already sent (own guard) | quiet | QUIET_ALREADY_SENT |
| hour's key already in the ledger | quiet | QUIET_LEDGER_HAS_HOUR |
| hour failed twice | quiet | QUIET_RETRIES_DONE |
| the held line also refused by the scan | held | HELD_BARE_REFUSED |
| page folder not private | held | HELD_STAGE_FOLDER |
| send ok, full email | sent | SENT_OK |
| send ok, "Nothing changed" email | sent | SENT_UNCHANGED |
| send result `sent` | sent | SENT_ELSEWHERE |
| send ok, body was HELD after a template refusal | held | HELD_TEMPLATE |
| send ok, body was HELD after a private-scan refusal (a name, path, token or secret) | held | HELD_PRIVATE_SCAN |
| send result `unknown` (killed after taking its claim) | failed | SEND_UNKNOWN |
| any other result | failed | SEND_ERROR_<kind> |
| an exception out of the body | failed | TICK_EXCEPTION |

Ruling note, for whoever reads the log later: `failed SEND_UNKNOWN` does not mean the mail was not sent. hourly's own state counts an `unknown` as sent, so later hours read QUIET_ALREADY_SENT; the line only refuses to claim a send it cannot prove. The same note goes in a comment above the code table.

## Tests, one per done line (a regression row seen failing before and passing after)

How each case is driven: ordinary cases through the command line against the stub (QUIET_OFF: no `notify_email`; QUIET_NO_CHECKIN: a check-in without "Coming up"; HELD_NO_MAIL_ENV: no mail.env; QUIET_ALREADY_SENT: a second tick in the hour; QUIET_RETRIES_DONE: stub status 500 on two ticks; SEND_ERROR_*: the stub failing; HELD_PRIVATE_SCAN: a planted private name). The hard ones run `hourly._tick` in a child python with one function replaced inside that child only: HELD_LEDGER_UNREADABLE (a corrupt `mail-ledger.json`), HELD_TEMPLATE (`mail_template.render` raising Refused), HELD_BARE_REFUSED (`gate.outgoing_refusal` always non-empty), HELD_STAGE_FOLDER (`stage_dir` returning None), SEND_UNKNOWN (`subprocess.run` raising TimeoutExpired with the key in the ledger), TICK_EXCEPTION (`summary` raising ValueError).

- Done line 1 (`hourly-outcome-line`): each row leaves exactly one line `<UTC %Y-%m-%dT%H:%M:%SZ> hourly <outcome> <CODE>` and nothing else; a tick that sends then a second tick in the hour leaves two lines, `sent` then `quiet` (never zero or three); the held-body-with-failing-send case leaves one `failed` line; a raising run leaves one line and still raises to its caller.
- Done line 2 (`hourly-outcome-module`): the helper is in hourly.py, `page.py` hash equals main's, no new file under skills/.
- Done line 3 (`hourly-outcome-all-four`, `hourly-outcome-no-names`): the four outcome words each appear, red on today's code; planted strings (a fake name in the subject and a goal name, a fake address in mail.env, a path in the check-in, and a made-up name plus a made-up home-folder path returned as the stub send's last `RESULT` word) never appear anywhere in the file, and the last becomes `OTHER`.
- Done line 4 (`hourly-outcome-unchanged`): the staged email, the mail ledger and `hourly.json` are byte-equal between today's hourly.py (`git archive` of main into a scratch copy of the WHOLE scripts folder, so `HERE` finds its own page.py) and the new one, for the same input.
- Unchanged hash plus a planted private name (`hourly-outcome-line`): one `held HELD_PRIVATE_SCAN` line, not SENT_UNCHANGED.
- Safety cases (`hourly-outcome-file-safe`): the log path a symlink or a hard link to `mail-ledger.json` leaves the ledger byte-equal and no line; a FIFO with no reader never blocks the tick; the path a directory; a read-only loop folder; each leaves the email and exit code unchanged.
- Red-first honesty: `hourly-outcome-module`, `hourly-outcome-unchanged` and the safety cases pass on today's code (nothing is written there), so each is made red by a recorded break, not by the old code: `regression.py red ID --break CMD` with a break that edits page.py, changes the email, removes O_NOFOLLOW, the link-count check or the O_NONBLOCK flag, or drops the `unchanged` clear; each benign variant also asserts its line IS written. They are labelled guard rows in the row text.
- Done line 5: the package check and the suite line; `package-rows-tracked` as on main (a new toy file under dev/toy is not a shipped file; the build confirms against that row).

## What could break

- A later edit adds an exit that does not go through `_end`: an AST case in the toy checks that every `Return` in `_tick` is `return _end(...)`, and the per-row drive catches the rest.
- #6034 renumbers or adds exits: the table is keyed on cause and the build re-lists the exits first.
- Growth and cost: one line per RUN (done line 1), so one per slow pass, including QUIET_OFF on a machine with notify off; the build measures the slow pass cadence and writes the rate in the PR notes (about 60 bytes a line); every run now also pays one `git rev-parse` in `lb.loop_dir`, even at the first exit (today that exit spawns nothing). Rotation is out of scope and named for a later goal.
- The log's meaning of `held`/`failed` can confuse a reader: the ruling note above is the mitigation.

## Out of scope

The email's content, timing, recipient and hold rules; page.py; the schedule's `tick.log`; rotating or pruning `hourly-ticks.log`; reading the log back anywhere.
