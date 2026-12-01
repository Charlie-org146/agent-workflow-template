# Design: every hourly run leaves one line saying what happened, with no names

Generated for goal hourly-outcome-log (idea step, condensed; unattended: no interactive questions, no web search, no second opinion).
Branch: loop/hourly-outcome-log. Status: DRAFT (no owner approval given by the worker). Builds nothing; nothing in hourly's files is touched until PR #6034 (hourly-email-match-example) merges.

## Problem

Done lines (frozen, `.loop/goals/hourly-outcome-log.md`): each hourly run appends exactly one line to the tick log: time, outcome (sent, held, quiet or failed) and a short reason code, never a name, address, subject, message text or path; written by hourly.py or a small helper (page.py doesn't grow); a toy shows each of the four outcomes leaves its line, red first, and that a planted fake name never appears; nothing else changes.

Today `hourly.tick` narrates only through `notify.say` (stdout, some lines carry text) and leaves no durable per-run record. When an hour has no email, nobody can tell from outside whether it was quiet, held or failed.

## What was checked in the code (read at head 9981e6f85, not run)

- Entry: `page.py` slow pass calls `hourly.tick(root, text, test)` inside try/except (about line 292); `tick` is in `skills/workflow-monitoring/scripts/hourly.py` (17,566 bytes; `page.py` is 20,469 bytes against the 20,480 line, so it cannot grow).
- `tick` has eight `return 0` exits (lines 182, 191, 202, 205, 207, 234, 238, 272), all but the last before the send; line 207 holds two causes: notify off or no "Coming up" in the check-in; no usable mail.env; ledger unreadable; this hour already sent (`sent_bucket`); key already in the ledger or the hour failed twice; the held-line retry also refused; the stage folder is not private. The last one (line ~272) is the normal end after a send attempt, with `result` from `page.py one` (`RESULT ok | sent | budget | stop | stuck | ...`, plus `unknown`/`timeout` set in hourly.py).
- A held line is itself sent: the private scan or a template refusal swaps the body for `HELD`, then the send runs (so "held" and a send result can both be true).
- `page.update(path, settle)` already records `sent_bucket` and a `failed` entry with `reason` (12 word characters of `result`).
- `notify.say` runs the text through the mail scrubber; the existing "private scan refused %s" line prints a place name, which is exactly what the new line must not carry.
- Package size: the package is at its file-count line (package-rows-tracked was KNOWN at 99 files, toy wants 98); a new script file would break it.

## Approaches

A. Helper inside hourly.py (`_log(folder, outcome, code)`, one call at each of the eight exits). Cost S (about 1.3 KB, hourly.py to roughly 19 KB, no new file). Risk Low: a write that fails is swallowed, so it can never stop or change an email; the one real risk is a missed exit, which the toy catches by driving each.
B. New module `outcome_log.py`. Cost S-M, cleaner separation, but adds a package file (breaks the file-count row) and a second place that must be kept in step with tick's exits. Risk Med.
C. Wrap `tick` (rename the body, log from a thin outer function from its return value). Cost M: the nine bare `return 0` would have to return a code, a bigger diff in a file under change by #6034. Risk Med (merge friction).

## Chosen: A

One small function in hourly.py, called once per exit, writing one UTC line `YYYY-MM-DDTHH:MM:SSZ hourly <outcome> <CODE>` with an O_APPEND single write (mode 0600) to a file beside `hourly.json` in the private loop folder (`hourly-ticks.log`). Everything on the line is a constant from a fixed table (a send result is mapped through a whitelist of the known words and anything else becomes `OTHER`), so no name, address, subject, text or path can reach it. A failed write is swallowed (the email never depends on the log).

Outcome and code table (draft): quiet: QUIET_OFF (notify off), QUIET_NO_CHECKIN, QUIET_ALREADY_SENT, QUIET_LEDGER_HAS_HOUR, QUIET_RETRIES_DONE; held: HELD_NO_MAIL_ENV, HELD_LEDGER_UNREADABLE, HELD_TEMPLATE, HELD_PRIVATE_SCAN, HELD_STAGE_FOLDER, HELD_BARE_REFUSED (when the held line itself is the email sent, the outcome is held and the code is the reason); sent: SENT_OK, SENT_UNCHANGED (the "nothing changed" email), SENT_ELSEWHERE (another machine's claim); failed: SEND_ERROR_<kind> with kind one of STOP, BUDGET, STUCK, TIMEOUT, OTHER; a killed send that took its claim logs `failed SEND_UNKNOWN` (operation ruling), never as sent; an exception out of the run logs `failed TICK_EXCEPTION`.

## What each done line needs

1. The eight exits each call the helper once; time, outcome, code, nothing else; a send that returns keeps its held/sent outcome.
2. hourly.py only; page.py byte-identical (a toy checks its size and hash against main).
3. Toys, red first on today's code (no line is written): one case per outcome driving `tick` in an isolated clone with a made-up mail.env and a stub send; one case planting a fake name in the subject, a path in a goal name and an address, and checking none appears in the file.
4. A toy compares the sent email's subject, body, ledger and `hourly.json` before and after: byte-equal apart from the new file.
5. The standard package line, with the file-count row unchanged.

## Open questions (builder decisions for the plan review, none for the owner)

- "The tick log" is read here as a new file in the loop folder. The schedule's existing `tick.log` (launchd stdout under `LOOP_SCHEDULE_HOME/log`) is written by the operating system's job and by other code on other machines; mixing the line into it would need that folder to exist and be writable from the slow pass. Recommend the new file; if the owner meant `tick.log`, it is a one-word path change in the helper.
- Settled (operation): `unknown` logs `failed SEND_UNKNOWN`, never as sent.
- Settled by the plan reads: the helper is still inside hourly.py, but `tick` becomes a thin wrapper over the old body so a raising run still leaves its line; the file is opened no-follow, non-blocking, regular files only.
- Wait for #6034 (it also changes hourly.py): the plan fixes the exit list after it merges.
