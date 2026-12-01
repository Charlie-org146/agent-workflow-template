# when anything waits on the owner, one page email reaches them within 5 minutes

- Slug: email-page
- Review: one
- Touches: docs/wiki/How-to-use-Autonomous-sizing.md, docs/wiki/How-to-use-Cheap-checks.md, docs/wiki/How-to-use-Check-in-and-board.md, docs/wiki/How-to-use-Checks-by-size.md, docs/wiki/How-to-use-Deliver-first.md, docs/wiki/How-to-use-Documentation.md, docs/wiki/How-to-use-Monitoring.md, docs/wiki/How-to-use-Operation.md, docs/wiki/How-to-use-Task-first.md
- ETA: 410 active minutes (estimate 325m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given an item waits on the owner, then one page email is sent within 5 minutes naming the goal, task, background (at most 5 lines), question, options with a recommendation, and the exact line to type and in which session; a toy shows it.
2. Given the item still waits, then a reminder goes after 2 hours, at most 3 emails for one item; an answered item sends none.
3. Every email goes only to the owner's one address and passes the private-name check before it is sent, or is held; no secret, token, home path or flow-file content is in it; a toy shows a held email.
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

BOARD-4 (on spec-BOARD), verbatim from the owner-approved page (C846, r2):

- OLD: "Text is plain and reads on a phone. One email stream carries the check-ins, and I answer by reply."
- NEW: "Text is plain and reads on a phone. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals with progress and ETAs. I answer by reply."

Choices: 1a dedicated sender account, 2a no quiet hours, 4a after task 25 and the two newsletter tasks, before the cleanup.

The owner's setup (sender account, app password, notify_email) is theirs; the goal never reads or writes the secrets or flow file.

## PR notes

- Tick 300 to 40 s to meet BOARD-4's 5 minutes (operation ruling TD3425; stricter than the 120 s first planned, because the full check-in takes about 25 s to render here, so the tick pages from the run records and the full check-in runs apart every 5 minutes). An agent installed before this change keeps 300 s until the owner reloads it: run `python3 skills/workflow-monitoring/scripts/mailbox.py install` and load the plist it prints. `page.py status` says which interval is installed.
- Pages are mailed only to the address in mail.env and only with `notify_email: true` in the owner's own flow file; the goal never read or wrote either. The owner adds the sender account to mail.env and turns the switch on.
- The hourly check-in mail now carries the headline only; every Needs you item is paged by `page.py`.
- Not built here (named follow-up for operation): a "N pages held" line in the check-in and the board (checkin.py, graph.py and board.py have no room).
- A new script, `page_fast.py` (the fast item source), is added beside `page.py` (BR-TWO-SOURCES); `page.py` alone would not fit its 20,480-byte cap.
- Two `test-automation-email.sh` checks ("codes documented", "schedule") also fail on a clean main; not from this change.
- Rules checked (each by name, by the review reader and the adversarial reader of the final pair, with its toy seen red first; the per-rule line is in the review record):
  - BR-TICK-300: the tick is cut at 39 s by a SIGALRM cap; the toy sums SOURCE+START+KILL+3*LOCK and shows the first page within 300 s with one skipped fire at the 40 s interval (114 s); red with a larger child kill (344 s) and with the cap removed.
  - BR-TWO-SOURCES: page_fast.py (run records) and the full check-in (rendered apart every 5 minutes) feed the same page.run: one key, one scan, one hold, one DIGEST_TO path; the fast source keeps the check-in's own filters (a stopped, finished or release-leave goal is not an item); a question seen by both is paged once; a flagged name from the fast source goes out as a bare page; red with the scan removed.
  - BR-ANS-HASH: the answered ledger key is `ans:<hmac>@<day>`; the ledger never holds sha1 of an item key.
  - BR-RELEASE-RESULT: a failed release prints stuck, and the same machine reclaims its own unsent claim; a sent page marks its claim with `!` so a lost state file cannot resend.
  - BR-ANSWER-WRITE: a marker that cannot be written is queued and the next tick writes it, the answer is delivered once; a marker neither written nor queued keeps the question pending.
  - BR-REPLY-ROUTE: a housekeeping page has no numbered answer and its reply goes to the operation session, even for a real goal.
  - BR-FLOOD-PRIORITY: questions are served first and housekeeping lines hold at most 4 of the 6 first pages an hour.
  - BR-REST-LIVENESS: one old tick work at a time; a pid file older than 10 minutes does not block it.
  - BR-CLAIM-VALUE: a free claim keeps its time in the value and not in the budget list; a plain claim is unchanged.
  - BR-BARE-NO-QID: the bare page has no question id and no pending record.
  - BR-EMPTY-BACKGROUND: `Background: none` on one line.
  - BR-CLAIM-LATE: a send killed at its limit keeps its slot and is not repeated before the reminder time.
  - BR-IDENTITY: a growing number in an item is one item; goals whose names differ in digits are two.
  - Guards: a page value that is not a map, an older page log, an unreadable pending file, the gate save keeping page.py state, a persistent stop backing off, the tick cap not swallowable, answered ending the item, the pending file read again at reply.
- Scripts added beside page.py (it would not fit its 20,480-byte cap): page_fast.py (the fast item source) and page_text.py (the page words and the leak check).
- Stated limits (found by the readers and accepted, each with a toy that shows the limit and nothing worse):
  - The 5-minute bound holds for what the fast source reads from the run records (a question, a merge waiting on review, a stalled, silent or held goal). Every other Needs you line (pool, hook, config, timer, archive, memory and plan holds, failed or stopped goals, other repos) comes from the full check-in, rendered apart at most every 5 minutes (it takes about 25 s here), so it can lag past 5 minutes. A failed or stopped goal also keeps its own existing mail.
  - A tick or child killed between the claim and the send loses that one page; the next mail for the item is the reminder two hours later (one of its three slots).
  - A send that died before its `!` mark together with a lost `notified.json` can resend one page.
  - An answered housekeeping line that recurs within 24 hours is not paged again; two questions of one goal that differ only in digits share one entry.
  - With no tick agent loaded there is no needs-you mail at all (`operate.py` still runs `notify.py send`, which now carries the headline only). The owner reloads the agent (first note).
  - A held line in the check-in and board is a named follow-up (no room in checkin.py, graph.py, board.py).
  - Stale-lock race (very rare: it needs a leaked lock and two waiters at the 60 s mark): its worst case is a duplicate or a missed page to the owner (two writers hold the notified.json lock, so one write is lost). It cannot skip the private-name scan, the hold or the fixed DIGEST_TO path: those run in the parent on the exact bytes sent, before any claim and independent of that lock. A stated limit, not a protected-class risk.
  - Named follow-ups from the readers, not fixed here: a stalled network in a ledger or claim call can eat the 39 s cut every tick (no page until it recovers; the cut keeps the tick on time); the tick start before the alarm (imports, the sweep, starting the slow pass) is not timed; the "held a new item" line repeats every tick while the flood guard holds an item (log noise only); a very long unbroken token in an item can be cut by the check-in's wrapping, so the two sources would key it differently.
  - The leak check also refuses the owner's address local part and compares mail.env values of 4 or more characters (found by the last readers, fixed with a toy).

  - Windows owner check (CI row win-posix-calls-gone): `stage_dir` in page_text.py already returns before its owner check on Windows (os.name == "nt": no uid exists there, and the staging folder sits in the user's own profile), so on Windows the uid check is skipped, not made portable by an ACL check; the POSIX line is unchanged (the folder must be a real directory, owned by the current user, mode 0700) and now carries the repo's "posix-only branch" marker the row looks for.
  - Red first for win-posix-calls-gone, verbatim: "SEEN RED win-posix-calls-gone on 2026-12-01" (`regression.py red win-posix-calls-gone --break` with a sed that restores the old line without the posix-only marker, on a HEAD checkout); the tool also wrote that red date into the row's field 5, which was discarded before pushing (an existing row must not change on this branch).
  - Windows (found by the readers of the win-posix-calls-gone fix): `Cut`, `cut` and a new `uncut` moved from page.py to page_text.py; `cut` and `uncut` do nothing where SIGALRM does not exist (Windows has no alarm, so the tick's deadline there relies on the existing time checks and kills; POSIX still arms the alarm); page.py's liveness probe of an earlier slow pass is now `proctree.probe` (the repo's portable helper) instead of `os.kill(pid, 0)`. New row `email-page-portable` reads the three new PASS lines. Named follow-up for the template, not this goal: the check behind win-posix-calls-gone has a regex hole (its `os\.kill\([^)]*, 0\)` pattern cannot match a call with nested parentheses, and no pattern looks for SIGALRM), so it did not flag these calls; the row is not changed here.
  - spec-BOARD hash row (C846, o1244 item 1, TD3481; the CI rows spec-pages-listed, docs-v2-repo-passes and review-findings-skill-lines failed with "SPEC_PAGE_HASH docs/wiki/spec-BOARD.md:1: the page differs from its recorded hash" because BOARD-4's approved text changed but the hash row did not): only the 64-hex field of the `page spec-BOARD.md` row in skills/workflow-docs/scripts/spec_data.tsv was replaced, with the output of `git show HEAD:docs/wiki/spec-BOARD.md | shasum -a 256`, which was `6ede2025a7aa6aa6e368c17a3e9f082b5a8c12bb8e14775f4f8c71ffda25e8c9  -` (the page was final at the email-page build commit 943e916e4; the old field was a164e1c90642d837a2a481b878d3716501ef9f7041281222440bfcb2ab7a7cc1). The docs tool has no hash command (spec.py only compares), so the value was computed from the committed page, not typed.
  - Freshness (the portability and hash-row commits made nine How-to pages STALE): re-stamped with the docs tool's own `python3 skills/workflow-docs/scripts/audit.py restamp-own email-page` (commit "Kept: email-page": nine lines in .loop/kept/email-page.tsv, no page text changed). `wiki.py prepare` only lists stale pages; it does not re-stamp. After that, `docs.py check` prints "DOCS OK: 22 pages" and spec-pages-listed, docs-v2-repo-passes and review-findings-skill-lines each pass alone.
