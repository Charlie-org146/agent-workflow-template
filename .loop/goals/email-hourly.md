# every hour, one email shows the owner the whole picture

- Slug: email-hourly
- Review: one
- Touches: not declared
- ETA: 410 active minutes (estimate 325m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given the hour turns, then one email lists every planned release, task and goal with progress and ETA, what slipped and what waits on the owner, in the board's order and readable on a phone; a toy shows the layout.
2. Given nothing changed, then the hour's email says so in one line.
3. A missed or failed send is recorded and retried once, never blocks a goal, and the same address and private-name rules as goal A apply.
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

BOARD-4 (on spec-BOARD), verbatim from the owner-approved page (C846, r2):

- OLD: "Text is plain and reads on a phone. One email stream carries the check-ins, and I answer by reply."
- NEW: "Text is plain and reads on a phone. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals with progress and ETAs. I answer by reply."

Choices: 1a dedicated sender account, 2a no quiet hours, 4a after task 25 and the two newsletter tasks, before the cleanup.

The owner's setup (sender account, app password, notify_email) is theirs; the goal never reads or writes the secrets or flow file.

Progress includes a 'Merged' section: every pull request merged today and since the last email, newest first, each with its PR, goal and task (C860). Line 1's layout toy shows this section.

## PR notes

- Builds on email-page (PR #6012): the branch holds an ordinary merge of its head; `hourly.py` imports page.py's address, env, hash, update, scan and send code (BR-DEPEND), no copies. Merge #6012 first.
- A pure move, named: page.py's `status` helper moved unchanged into page_text.py to free bytes (page.py would not fit its 20,480-byte cap otherwise). The toy still runs `page.py status`.
- Mail stays off until the owner turns on `notify_email` in their own flow file and loads the tick agent; the goal never read or wrote the flow file or the secrets. The hourly email rides the slow pass of the page tick (apart from the 40 s tick), at most one per UTC hour, to the one address in mail.env, after the private-name scan on the exact bytes (a refused email becomes one bare line; no list means nothing is sent).
- The hourly email lists, in this order: headline, Slipped past ETA, Waiting on you, Goals (progress and ETA), Releases with their tasks and goals, Coming up, and a Merged section (every pull request merged today and since the last email, each with its PR, goal branch and task, cut at 30 lines; only number, branch and merge time are read from GitHub, never titles) (C860). Plain text, at most 60 columns.
- BR-RELEASES (operation TD3477): tasks are grouped by the "- Release:" line of their task file, with their goals, progress and ETA; a task with none (or "none ...") goes under "No release"; nothing is invented; no GitHub milestones.
- An hour with nothing changed is one line. The no-change hash covers progress, ETAs, counts, items and merged pull requests; the clock, the machine and pool lines, a shrinking time-left countdown (goal rows and task ETAs) and the missed-hours line are not in it.
- A failed send is recorded (`hourly.json`, reason word only) and retried once on the next pass, then left; a killed send that took its claim counts as sent-unknown; a missed hour is named in the next email; none of it runs inside the page tick or blocks a goal.
- Rules checked, each with its toy seen red under a break (the review record names them): BR-SOURCE, BR-DETACH, BR-NOCHANGE-HASH, BR-MISSED, BR-MERGED-GH, BR-DEPEND, BR-PRUNE, BR-LEDGER-FAIL, BR-DRYRUN (a dry render on the real check-in found an 87-column merged line and goals listed twice; both fixed), BR-HOURLY-TICK (its toy stays green under its break: the ledger claim in page.py one also stops a second send, so the early return is defense in depth), BR-HOURLY-RETRY, BR-MERGED-LIMITS, BR-QUIET, BR-ORDER, BR-RELEASES.
- Named follow-ups (found by the readers, not protected-class, no done line broken, not fixed here):
  - a second email in one hour is possible if the local ledger file is deleted or reset between two passes of that hour (hourly.json's sent bucket is not checked);
  - a release beginning with "none" (for example "nonexistent-fix") is shown as No release;
  - a change only in Goal sizes or Dependencies does not reach the email, so a "nothing changed" line can overclaim;
  - a goal-row time-left cell with no trailing comma still counts in the hash;
  - an item's options text is cut at 200 characters and items past 12 are only counted; two tasks with the same title collide; a goal title containing " | " shifts table columns; two goals with the same title, status, progress and ETA merge;
  - `summary()` keeps a `missed` parameter that `tick` no longer passes;
  - the toy has no case for the first-email today-only rule or a send killed after its claim;
  - the commit author is a GitHub noreply address that shows a first name and a login (decide before a public repo).
- Commit eb1716ae1 was committed with its new toy still red (the task time-left fix was incomplete: the missed-hours line was also inside the hash); the next commit, 3f6d36d0e, fixes the code and the toy and the toy is green there. It stays in history, no rewrite.
- BR-HOURLY-TICK is proven red by its own toy since 28e867a3c: the tick's sent-hour guard in hourly.json is isolated by wiping the ledger file, so only that guard stops a second email in the hour. The four email-hourly regression rows were each run through `regression.py red` with a break and are seen red.
- BR-PAGE-FAST-LIMIT (operation TD3490, fixing #6012's adversarial finding): page_fast cuts each gh call at 2 s and stops them together at 5 s (past it a goal's merge state is unknown, so its page goes), so a slow GitHub cannot eat the page tick; the tick builds no page text while `notify_email` is off; `page.py status` survives a page value that is not a map. Each has its toy seen red first (the slow-gh stub: 160 s with the limits removed, 6 s with them).
- Named follow-ups from the same reader, not fixed here: a flood-held item prints its NOTIFY line on every tick (log noise only); a slow pass hanging past 600 s can start twice on Windows (the pid check treats the old pid file as stale).
- Named follow-ups from the counted reader over BR-PAGE-FAST-LIMIT (all low, none protected-class, not fixed here): the budget check runs before the shared merge-state cache is read, so a goal already known merged can be skipped once the 5 s are spent and get one spurious "merge waiting on review" page (never a hidden one); `cache_path`'s own `git rev-parse` (5 s) is outside the 2 s gh cut though its time counts in the budget; a non-numeric `LOOP_PAGE_GH_LIMIT` or `LOOP_PAGE_GH_BUDGET` raises inside the tick and stops that pass (operator-only); `board_lines.TIMEOUT` stays at 2 s for the rest of the tick process.
- Named follow-ups from the plan readers at the final head (non-protected, not fixed here, per the stop rule):
  - the email's order is a deliberate reorder for a phone (headline, Slipped past ETA, Waiting on you, then Goals, Releases, Coming up, Merged), not the check-in's own section order;
  - the plan promised a hourly-side check of BOARD-4's wording; the email-page toy holds that check (the Merged-newest-first and no-flow-file toys the plan also promised are built);
  - the plan's `hourly.py status` command is not built (failed and held state shows in the printed lines and `hourly.json`);
  - an empty or truncated check-in render returns silently instead of recording a failed render (not a send failure; no email goes);
  - the `status` move into page_text.py is a move plus type guards (a page value that is not a map no longer breaks it), the guards being part of BR-PAGE-FAST-LIMIT;
  - the hourly tick runs in the slow pass with only the 25 s send-child kill (the plan said a 60 s child kill); the one-line "nothing changed" email drops the time zone;
  - `leak()` does not catch a non-home absolute path (for example under /opt or /private) in a task name or release line (already so in email-page; the private-name scan covers the names).
- Named wording and layout follow-ups from the design reader (not protected, not fixed here): "ETA counting down" for a running task could name the real time left; "No release" reads like a release and is counted in "Releases (N)"; the Merged heading is long; "No email went for N hour(s)." sits mid-email; empty sections print a header (for example "Slipped past ETA (0):"); goals under a task are not indented; a release header carries no progress or ETA roll-up; "ETA passed" says nothing of how late; the one-line quiet email has no time zone; the headline counts sessions where the subject counts goals; the wiki wording matches the code's; the plan's Merged line shape `#PR goal - task` is printed as `#PR branch (task: ...)`.
- Named follow-ups from the engineering, design (full read) and red-team-2 readers (not protected, not fixed here): a `Cut` landing inside `hourly.tick` while the send child runs skips the code that records the outcome, so `hourly.json` keeps nothing for that hour and the next pass sees the ledger claim and stops; the tick reads the ledger before the sent-hour guard (with machine sync on that is two git calls per slow pass for nothing); `page.update`'s result is not checked, so a stuck lock loses the record of a send or a failure; the no-change hash cannot see changes behind the display caps (goals past 40, needs past 12, coming up past 15, releases past 12); "Waiting on you (N)" and the subject take N from the check-in headline, which can differ from the bullets; releases sort as text (v1.10 before v1.9); the Slipped, releases, goals-per-task and Coming up caps print no "... N more"; a Needs-you bullet drops its options (the page email carries them); a gh outage puts "(not read: gh did not answer)" into the hashed body and so flips the quiet hour; the quiet line's "since HH:MM" is the last email time, not the last change. Red-team 2's finding that a network-down hour is recorded as sent was traced and does not hold in production: the send child runs `page.clean_env`, which sets the mail retry wait to 2 s, so two connect failures end as "refused", the claim is released and the hour is recorded as failed and retried once.
- Named follow-ups from the final review pair (none confirmed as a break; stated limits, not fixed here):
  - the no-flow-file toy (fixed after the final pair, at operation's ruling) audits hourly.tick in the sent, quiet, held, failed and gh-failure branches for an open of a flow, mail.env or secrets path from any module and for a subprocess or os.system naming one; it excludes only notify.enabled (the notify_email switch), notify.load_env (the address and sender secret), machines.shared (the machine-sync switch, also called by mailbox.ledger and mailbox.claim and once by hourly.py itself) and the page.py send child, each an existing email-page or mailbox read; each widening was seen red by adding such a read;
  - `page.py one` maps any exception inside the mail call to "unknown", so a non-network failure inside `deliver` (a TLS or reply-parse error) is recorded as sent for the hour and not retried (the same behaviour as email-page's page);
  - a running task's bare countdown ETA is shown as "counting down" and kept out of the no-change hash, so a real slip of a running task (1h to 5h left) alone does not send a full email; it shows once "ETA passed";
  - `gh` is cut at 10 s, but a grandchild of `gh` holding the pipe open could delay the slow pass (never a goal) up to its 240 s alarm.
