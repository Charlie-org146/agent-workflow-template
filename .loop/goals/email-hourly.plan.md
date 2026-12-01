# Plan: email-hourly, every hour one email shows the owner the whole picture

## Implementation plan

Goal file `.loop/goals/email-hourly.md` (four frozen done lines). It builds on email-page's design (its plan file, read-only): the HMAC ledger keys, the same private-name scan and hold, the same fixed DIGEST_TO path. Sizes measured at the plan's head: notify.py 20,452 bytes, mailbox.py 19,259, mail.py 18,377, checkin.py 20,297 (cap 20,480 each; none of them is edited here). The new file `hourly.py` stays under the cap. No code is edited until email-page's build has committed its files (shared notify.py, mail.py, mailbox.py, page.py).

Files: skills/workflow-monitoring/scripts/hourly.py, skills/workflow-monitoring/scripts/page.py, dev/toy/test-email-hourly.py, .loop/regression.tsv, docs/wiki/How-to-use-Monitoring.md, docs/wiki/How-to-use-Check-in-and-board.md, docs/wiki/Tests.md
Lines: 320
Gates: private-name scan on every outgoing email, package suite, docs audit
Classes: none

### 1. When the hour turns (done lines 1 and 2)
The mailbox tick (after email-page it is a thin call into `page.tick`) gains one line in `page.py`: after the page pass, `page.tick` runs `hourly.py tick` as a child process with a hard kill (60 seconds) so it can never delay a page or block a goal; any outcome ends the tick with code 0. `hourly.py tick` sends only when the hour bucket, `floor(epoch / 3600)` in UTC, has no ledger claim. The claim key is `hr@<hmac>` where `<hmac>` is the first 16 hex of an HMAC-SHA256 of the bucket number keyed with the sender secret from mail.env (read through `notify.load_env`, exactly email-page's construction for its slot keys), written through `mailbox.claim(folder, key, ..., free=True)` so the hourly email does not use the daily budget. Every machine with the same mail.env computes the same key, so two machines send one email in an hour (a send straddling a UTC hour boundary can go once from each, a stated limit). The ledger never holds item text, goal text, a path or a private name.

### 2. The email (done line 1)
Plain text, 60 columns, readable on a phone, built from the live check-in rendered by `checkin.py` (30 second limit; a failed, empty or truncated render sends nothing and records `failed render`). Subject `Hourly: <n> goals, <m> need you` (counts only). Body, in the board's order: a headline line; `Slipped:` first when anything is past its ETA; `Waiting on you:` each question as a one-line item with the goal slug; then the board's sections (Release goals, Merge queue, Task queue, Workers, Shipped), every planned release, task and goal with its progress and ETA; then `Merged:` (C860): every pull request merged today and since the last email, newest first, each as `#<PR> <goal> - <task>`, from `gh pr list --state merged` (10 second limit, cut at 30 lines) with the goal found from the branch name `loop/<slug>` and the task from the goal file's first heading, or `-` when none; the section is omitted when nothing merged. A toy builds a fixture check-in and shows the layout, the order, the 60 columns and the Merged section.

### 3. Nothing changed (done line 2)
The page body with digits and clock times masked is hashed and kept in a local file (`<git common dir>/loop/hourly.json`) with the bucket. When the hash equals the last email's, the hour's email is the one line `Nothing changed this hour (<HH:MM> <zone>).` and nothing else, sent through the same scan and hold path. The first email on a machine sends the full picture. A toy shows both.

### 4. Failed sends (done line 3)
A missed or failed send is recorded in `hourly.json` (`state: failed`, the bucket, a reason word, never text) and retried once on the next tick (the claim is released after a refused send, kept after an unknown one, as in email-page's child); a second failure is recorded and left, with a NOTIFY line (the reason word and the bucket only) and `hourly.py status`; the next hour starts clean. Nothing here blocks a goal, a tick or the check-in. A child killed at its limit gives `unknown` when the ledger holds the claim and a retry when it does not.

### 5. Recipient, private names, secrets (protected: done line 3)
The recipient is only `DIGEST_TO` from the fixed default mail.env, resolved once through `notify.load_env`, validated by email-page's `fullmatch` and passed by its sha256 to the sending child, which loads mail.env itself and compares; the environment cannot supply a different address or file (the child removes every `DIGEST_*`, `CLOUDFLARE_*` and `SMTP` variable and `LOOP_MAIL_ENV` unless the toy-only `--test-mail-env FILE` argument is given; the tick never passes it). The same private-name scan and `leak()` run on exactly the subject, text and html that go out, written to the same 0700 temp folder with `O_EXCL`, hash-checked by the child and deleted in a `finally`; a refused email becomes the bare line `Hourly summary held: read the check-in in the operation session.` through the same scan, with no goal name, item text or question id; with no private-name list the email is held (no claim, retried every tick, a NOTIFY line and `status` say how many). The code never reads or writes the owner's flow file or secrets file except through the existing `notify.enabled`, `mailbox.budget_of` and `notify.load_env`; NOTIFY, status and held lines contain a reason word, the bucket and counts, never item text, an address or a secret value. A toy puts a private name in a goal slug and greps all printed lines; another sets a hostile `DIGEST_TO` in the environment and sees it ignored.

### 6. BOARD-4 (protected)
This goal edits no BOARD-4 text. The spec text is email-page's change (its NEW wording already says "every hour the whole picture of releases, tasks and goals with progress and ETAs"); a toy reads `docs/wiki/spec-BOARD.md` and fails if the hourly email does not match that sentence's parts (progress, ETA, releases, tasks, goals). Two how-to lines are made true (`How-to-use-Monitoring.md` and `How-to-use-Check-in-and-board.md`).

### 7. Tests and package (done line 4)
`dev/toy/test-email-hourly.py` (hermetic: temp repo, temp flow file, temp mail.env, a local stub, never real mail), every assert a `PASS:` line read by a new row in `.loop/regression.tsv` (goal email-hourly:1 to 4; new rows only, no existing row changed), each row seen red on a committed head. Cases: the layout and order; 60 columns; Slipped first; the Merged section newest first with PR, goal and task; nothing changed gives one line; the first email is full; one email per hour on two passes; two machines sharing the ledger send one; a failed send retried once then left; a down service never blocks the tick; a killed child settled both ways; a hostile DIGEST_TO ignored; a private name gives the bare line; no private list holds; no flow or secrets file is read (a toy fails if either path is opened). The package and suite line: the package check and the lane's local rows are run, their commands and lines reported, no PASS claimed for the GitHub-run rows.

### 8. Owner setup and PR notes
The sender account, app password and `notify_email` are the owner's (the goal never reads or writes the secrets or flow file). PR notes: the hourly tick rides email-page's tick; the Merged section's source; the stated limits (UTC-hour straddle; a changed-hash line after a masked-digit change).

### 9. Named build rules
Each is checked by its name in the build reviews and its toy is seen red first before qa. Rules that touch the recipient, the private-name check or hold, the secrets or flow file, or BOARD-4's text are not in this list: those are fixed above.
- BR-HOURLY-TICK: the hourly child never delays the page pass: it runs after it with a 60 second kill and the tick ends 0.
- BR-HOURLY-RETRY: a failed send is retried once, a second failure is left; a toy shows no third try in the hour.
- BR-MERGED-LIMITS: the Merged section is cut at 30 lines, `gh` has a 10 second limit, and a failed `gh` call omits the section and says so in one line instead of failing the email.
- BR-QUIET: no quiet hours (choice 2a); a toy shows an email at every hour bucket.
- BR-ORDER: the email's sections follow the board's order as `checkin.py` prints it, read from the rendered text, not re-derived.
