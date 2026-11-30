# Plan: email-page, a one page email within 5 minutes when something waits on the owner

## Implementation plan

Goal file `.loop/goals/email-page.md` (four frozen done lines). Files: `skills/workflow-monitoring/scripts/page.py` (new, about 8,500 bytes), `skills/workflow-monitoring/scripts/notify.py` (20,452 of 20,480 bytes: a docstring phrase is shortened to make room for one call and one "covered" rule; measured after each edit, never over 20,480), `dev/toy/test-email-page.py` (new toy), `.loop/regression.tsv` (rows only), `docs/wiki/spec-BOARD.md`, `docs/wiki/Home.md`, `README.md` (BOARD-4 text only), `docs/wiki/Monitoring.md` (one line, stamp via docs.py).

Files: skills/workflow-monitoring/scripts/page.py, skills/workflow-monitoring/scripts/notify.py, skills/workflow-monitoring/scripts/notify_gate.py, skills/workflow-monitoring/scripts/mailbox.py, skills/workflow-health/scripts/mail.py, dev/toy/test-email-page.py, .loop/regression.tsv, docs/wiki/spec-BOARD.md, docs/wiki/Home.md, README.md, docs/wiki/Monitoring.md
Lines: 400
Gates: private-name scan on every outgoing page, package suite, docs audit
Classes: none

### 1. The page (done line 1)
`page.compose(folder, key, slug, item, repo)` builds plain text: `Goal:`, `Task:`, `Background:` (at most 5 lines, wrapped, cut with "..."), `Question:`, numbered `Options:` with one "(recommended)", and `Type:` naming the exact reply and the session (`reply "<n>" to this mail; the operation session records it` or the session id from the pending record). Options and the recommendation come from `mailbox.options`; risky wording keeps the existing rule (typed words needed). Subject `Page: <goal> needs you [<qid>]`. Task and Background come from the item text and the goal file's first heading; nothing else is read. The pending record is written the same way `mailbox.compose` does so a reply still resolves.

### 2. Within 5 minutes
`notify.py send` already runs after each check-in. It additionally calls `page.send(...)` for kind "needs you" events and treats them as covered for the old one-line mail, so one item makes one mail. `page.py send [--root DIR]` is the same pass alone, cheap (no check-in render), so a watch tick or the operate timer can run it every minute; the first-seen time of each item is kept in `notified.json` under `page`, and a toy proves a page is built and sent on the first pass after the item appears.

### 3. Reminders (done line 2)
`notified.json` `page[key] = {first, last, count}`. A still-waiting item is mailed again when `now - last >= 120 minutes` and `count < 3`: at most 3 mails per item. An item gone from Needs you or answered (mailbox.json entry has an answer) is closed and sends none. Times come from the clock the toy injects; no sleeping.

### 4. Address and private-name check (done line 3)
Only `DIGEST_TO` from mail.env is used; no address is read from an item, a reply or a file. Every page and reminder goes through `notify_gate.outgoing_refusal` on subject, body and html, and a new check refuses text holding a home path, a flow-file mention, a token-looking string or any mail.env value (`mail.scrub` runs first). A refused page is held: not sent, its pending entry dropped, the item's page state marked `held` (no resend loop), one `NOTIFY: held` line printed without the refused word. Toys never send: they replace `mail.deliver` and use a temp `LOOP_FLOW` and `LOOP_MAIL_ENV`; the real flow file and secrets are never read or written.

### 5. BOARD-4 (this goal only)
`docs/wiki/spec-BOARD.md`, `Home.md` and `README.md` change from the OLD text to the NEW 54-word text in the goal's Notes, verbatim, and nowhere else. Stamps via the repo's own docs route.

### 6. Tests and package (done line 4)
`dev/toy/test-email-page.py`, hermetic, each assert a `PASS:` line, each read by a row in `.loop/regression.tsv` and seen red first: page has all six parts and at most 5 background lines; sent within 5 minutes of first sight; reminder at 2h, none at 1h59; cap of 3; answered item sends none; only DIGEST_TO; held page for a private-name hit, a home path and a secret; BOARD-4 text equals NEW. Package: the full package suite is run once and its line reported with the exact command.

### 7. Owner setup (theirs)
They add `"notify_email": true` to their own flow file and the sender account to mail.env. The goal prints these lines for them and never reads either file.

### 8. Order
Build page.py and the notify hook, toy and rows, BOARD-4 text, docs audit; review; qa; `goal.py pr`. Merge is operation's.

## Accepted amendments

Each is part of the plan above, supersedes any earlier line it contradicts, and is built and tested as written (from the CEO, design, engineering and red-team reviews).

A1. Trigger (done line 1). `mailbox.cmd_tick` (agent every 300 s, has byte room) gets one call to `page.py send`; page mail goes only when the item has waited at least 1 minute and the pass finds it, so the worst case is the 300 s tick plus run time, stated as "within 5 minutes, margin = send time" and proven by a toy that runs the real tick entry point against a fixture item. A readiness row (`notify.py ready`) reports whether the tick agent is installed. The baseline pass of `notify.py send` does not apply to pages: an item already waiting when the feature first runs is paged.
A2. Hook placement. `notify.py` is not grown (28 bytes of room). The "covered" rule and the page call sit in `notify_gate.py` (about 15 KB room) as `gate.page_covered(...)`, with a one-line call in `notify.py` only if it fits after measuring; otherwise `page.py` marks `sent[key]="paged"` itself and `notify.py` already skips keys present in `sent`, so no `notify.py` edit is needed.
A3. One dedupe key. `page.py` writes `sent[key]="paged"` into the same `notified.json` map before delivering (the existing "mailing" step), so the one-line path and the page can never both mail one item. Reminder state is `sent`-adjacent: `page[key] = {first, last, count, state}` in the same file, written under a lock (mkdir lock, reload state before each save). Two concurrent processes toy asserts one mail.
A4. Ledger. Every page and reminder claims `mailbox.claim(key + "#<n>")` from the shared ledger, so two machines cannot both send it; a budget refusal leaves the reminder count unchanged and is retried, and is printed and shown in the next check-in.
A5. Answered. `mailbox.cmd_reply` success writes `answered` into `page[key]`; `page.py` checks it before any send and never calls `compose` for a closed item (so the pending entry is not recreated). Key = item text with its own first-seen stamp, so a different item of the same shape does not inherit a count; an item that returns after an answer starts new.
A6. Held. A refused page keeps its claim released, drops its pending entry, never falls back to the one-line mail, is retried after a bounded interval (30 minutes, at most 3 tries), and the next check-in and board show "N page(s) held" with no refused word. A safe fallback page with only the goal slug and "an item waits; open the operation session" goes through the same scan; if that is refused too it is held. A missing private list is a toy case (held, fails closed).
A7. Address and host. The recipient is only `DIGEST_TO`. The SMTP or API host is taken from mail.env or an allowlist, never from `.loop/config.json` text alone; a toy sets a hostile `smtp_host` in the fixture config and asserts nothing is sent to it. Leak check: besides `scrub`, the page refuses mail.env values (8 or more characters; flow-file values are never compared, see A11), home-directory paths (the macOS, Linux and Windows forms), and tokens (long mixed alphanumerics of 24 or more characters, and `ghp_`, `sk-`, `xox` prefixes); `~/.workflow-loop` alone is allowed (toy for the false positive). Background comes only from the item text, cut to 5 lines of 60 columns.
A8. Layout. 60 columns; order Goal, Task, Question, Options, Type, Background; options cut at 100 characters; the `Type:` line has one form: `Type in session <name>: <exact line>` when the pending record carries a session, otherwise `Reply to this mail with: <n>`; a risky item shows `Reply to this mail with your own words: <text>`. Reminder subject `Reminder 2 of 3 (waiting 4h): <goal> needs you [<qid>]`, the third says "last reminder", and the first line repeats it.
A9. Reminder and budget. A reminder uses the ledger key in A4; the 3-per-item cap counts mails actually sent; an `unknown` send outcome is kept (not retried as a duplicate) and does not advance the count.
A10. Toy additions: real tick entry point; two processes at once; temp private list seeded (clean page sent, hit page held, missing list held); the capture of the delivery request to a local test server asserts the recipient; longest line at most 60; Question before Background; reminder header; budget exhaustion; hostile smtp_host; a crash after "mailing"; one full page snapshot for a person to read. BOARD-4 is its own commit. Verify by hand (delivery fills the section): a person reads one toy page on a phone width and finds the six parts, Expect: the exact line to type.

A11. Fixes after the second red team (these replace the contradicting parts of A1 to A9).
- Timing: a page goes on the first pass that sees the item (no 1-minute wait); first-seen is recorded then. The tick interval in `mailbox.cmd_install` goes from 300 s to 120 s, so detection is at most 120 s and the margin to 5 minutes is the send time; a toy runs the real tick on a fixture and asserts the page within one tick.
- One path only: `notify.py events()` classes every "needs you" event as "covered" (page.py owns them), so the one-line mail never goes for them. `notify.py` is trimmed in its usage docstring (prose only, at least 200 bytes) to carry that one change; measured, never over 20,480; if it cannot fit, the change moves to a `notify_gate` function that `events()` already imports. Pages ignore the first-run baseline, so an item already waiting is paged.
- Lock: `notify_gate.save` (every writer of notified.json, notify.py included) takes the same mkdir lock and merges the on-disk `page` map before writing, so no writer can overwrite another's reminder state; the two-process toy covers notify.py and page.py together.
- Type line: the pending record gains a `session` field only when a run record names one; otherwise the line is `Reply to this mail with: <n>`. No claim of a session id otherwise. Options are cut at 100 characters and wrapped to 60-column lines; the toy checks the longest line.
- Key and answered: the page key is the normalized item text plus its first-seen stamp, looked up in `page[]` by normalized text; an answer by mail sets `answered`; an answer typed in the session closes the item when it leaves Needs you (stated; the toy covers both).
- Host: the host and port come from mail.env (`DIGEST_SMTP_HOST`, `DIGEST_SMTP_PORT`) or the built-in default, and `mail.settings` ignores `smtp_host` in `.loop/config.json` for every path, the one-line path included; mail.py has about 2 KB of room (measured).
- Leak check: flow-file values are not compared (the goal never reads that file); the check compares mail.env values, home-path patterns and token patterns only; values shorter than 8 characters are not compared.
- Files lines list mailbox.py (about 1.2 KB room, measured), notify_gate.py and mail.py.
