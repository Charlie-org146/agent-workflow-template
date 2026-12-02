# every hourly run leaves one line saying what happened, with no names

- Slug: hourly-outcome-log
- Review: one
- Touches: skills/workflow-monitoring, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv
- ETA: 550 active minutes (estimate 439m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Each hourly run appends exactly one line to the tick log: the time, the outcome (sent, held, quiet or failed), and a short reason code (for example HELD_PRIVATE_NAME, QUIET_NO_CHANGE, SEND_ERROR_<kind>). It never includes a name, an address, a subject line, message text or a path.
2. The line is written by hourly.py or a small helper module. page.py doesn't grow (it's near its 20 KB cap).
3. A toy shows each of the four outcomes leaves its line, red first on today's code. Another toy shows a planted fake name never appears in the line.
4. Nothing else changes: the email's content, timing, recipient and hold rules are untouched.
5. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- Every hourly run now appends one line to a new file, hourly-ticks.log, in the loop folder beside hourly.json: `<UTC time> hourly <outcome> <CODE>`, outcome sent, held, quiet or failed, the code a constant. Only hourly.py changed; page.py is byte-identical to main and no file was added under skills/. A run killed from outside (SIGKILL, os._exit, the slow pass's timeout kill) cannot log.
- Rulings (operation, TD3532): the log is a NEW file, hourly-ticks.log, not launchd's tick.log. A killed send that took its claim is logged `failed SEND_UNKNOWN`, never as sent: hourly's own state counts it sent (later hours read quiet QUIET_ALREADY_SENT), so the line only refuses to claim a send it cannot prove.
- The wrapper (accepted as part of design A): tick() wraps the old body as _tick(); every exit returns through _end(); an exception logs once and is re-raised. One code was added to the plan's table because main's compose path catches any error: HELD_COMPOSE_ERROR.
- Cost: one line per run (one per slow pass, QUIET_OFF included), about 60 bytes, and one `git rev-parse` per run (lb.loop_dir) even at the first exit; the file is never rotated or read back here.
- The `unchanged` flag's clear at the private-scan swap cannot be seen red: _out() tests `why` before `unchanged`, so the clear is belt-and-braces with no behaviour behind it (kept on purpose).
- Seven per-code "no planted name or path" checks are in the toy but not in the rows' greps (only SEND_ERROR_OTHER and the whole-log search are); on the old code they pass vacuously.
- Test side (rule 7, console record C1250): the toy and six rows were committed as approved; each row was seen red on a recorded break and a do-nothing break stayed green on all six. 38 checks pass on this code; against main's scripts 21 behaviour cases fail and 17 guard cases pass.
- Done lines 2 and 4 are review-time evidence: the proofs that page.py is unchanged, no file was added under skills/ and the emails and hourly.json are byte-equal with main's code compare this change with its base, so they live in `python3 dev/toy/test-hourly-outcome.py --goal-only`, which no regression row, workflow or other toy calls (patch #3, console C1295). Run at code head 7a43bf3269f8c4c26ae5d1ae85a09e9478a2e859 (the only commits after it are goal-file commits), verbatim:

      PASS: the emails the stub got and hourly.json are byte-equal between main's code and this code
      PASS: page.py is byte-identical to the base branch's
      PASS: no new file under skills/ since the base branch
      ALL PASSED

- The default toy and the six land rows keep only lasting checks (the lasting half of done line 4: a log that cannot be written changes nothing). Review notes kept: an absent loop folder is made even on the early exits; the log is silently absent on Windows (the toy skips); a Cut or Ctrl-C after the claim logs `failed TICK_EXCEPTION`; the file-safe row ticks only the quiet exit (the send path is covered by the lasting check); one failing check reds all six rows because each runs the whole toy.
- QA finding, not fixed: a send the mail service refuses is printed `refused` by page.py, which is not in KINDS, so it logs `failed SEND_ERROR_OTHER`; adding REFUSED and ANSWERED to KINDS is a one-word follow-up.
- qa ran the tool's lane at b973d7548: 9 passed, 2 known (ls-judge-login, ls-size-budget: #5343), 0 failed; 844 rows are claimed covered by L1 and rest on the PR's GitHub run.
- The QA finding above (a refused send logs SEND_ERROR_OTHER because `refused` is not in KINDS) is left as it is, safe and not a regression, and filed under the converge rule as dlf hourly-outcome-log-qa-1.
- Safety scan: a test loosened (the toy's checks moved behind --goal-only), approved by the console in C1250 and C1295.
- On a machine without os.getuid or os.O_NOFOLLOW (Windows), the outcome log writes no line, so done line 1's 'each run leaves one line' holds only where the hourly email runs (the Mac). Console C1340.
