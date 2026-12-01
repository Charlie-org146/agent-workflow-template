# the hourly flood cap counts only delivered pages, and the oldest held page goes first

- Slug: flood-count-fix
- Review: one
- Touches: skills/workflow-monitoring/scripts/page.py, dev/toy, .loop/regression.tsv
- ETA: 540 active minutes (estimate 429m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. An undelivered attempt doesn't count toward the per-hour cap, and the cap value is unchanged.
2. Once the cap frees, the oldest held page is sent first.
3. A toy shows both, red first on today's page.py.
4. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- The change, in page.py: an undelivered first attempt (anything but `ok` or `unknown`) takes back exactly the one `page_log` row it wrote and clears its `logged` flag when its count was 0, so it is counted when it is finally delivered (`sent` and `answered` keep `logged`); a cap-held item records `wait` (when it was first held) inside its own `page` entry, set once, and the todo sort puts the item held longest first within a class (questions still first, housekeeping still at most 4 of 6, the cap still 6); a `wait` that is not a number is ignored and a future one clamped. No edit of notify_gate.py (its save keeps `page`, so `wait` survives).
- A pure move, named: `due` and `log_first` (with `EVERY` and `HELD`) moved unchanged from page.py into page_text.py for the byte cap (page.py is 20,343 of 20,480 bytes); the one change inside `due` is that an entry holding only `wait` is "first". Files outside the goal's Touches: page_text.py and .loop/regression-relevel.tsv (rows added by the tool).
- Toy dev/toy/test-flood-count.py: red first on the page.py before the fix (4 of its first 7 checks fail: 6 rows left by refused attempts, 6 of 8 tried, a refused page removes a delivered page's row, the newer item goes first), green after. Two regression rows (flood-count-delivered, flood-count-oldest) each seen red through `regression.py red`. The email-page toy (104 PASS), email-notify, email-hourly, relock and restart-tick toys pass; test-stale-code-page.py has 3 FAILs that also fail on origin/main.
- A scan-held page still counts toward the cap (#6012's toy asserts it); this goal does not change that.
- BR-RETRY-BOUND is built (operation's ruling): a `budget` result (a send killed before it reaches the mail service, or an own young claim) counts as a try like `refused`, `stop` and `stuck`, so with undelivered attempts uncounted a failing send is still tried at most 3 times in a row and then waits 2 hours. Toy: ten passes 40 s apart with a refused page make 3 attempts, and with the send child killed before the claim (LOOP_PAGE_ITEM_KILL=0.01, a fake mailer cannot return `budget` directly) make 3 attempts; red first (10 attempts without the bound).
- Named follow-ups (not fixed here): a run killed or cut between reserve and settle leaves its row counted until it ages out (stale() resets the entry; no worse than before); the held-since time of an item the pass never reaches before its 5 s start limit is recorded only when it is next reached.
- Named follow-ups from the adversarial reader at f4c4120c2 (none breaks a protected class, not fixed here, per the stop rule; the first one is about how many scan-held pages count toward the cap, which operation ruled stays as it is):
  - a scan-held first page is logged at hold time and keeps `logged`, so when it is finally delivered it adds no row: after a private-name fix, held pages can deliver beside new ones and exceed 6 delivered first pages in that hour (operation ruled that a scan-held page keeps counting; the toy has no scan-held case);
  - a child that crashes with an unrecognized last line is not counted as a try (only refused, stop, stuck and budget are), so it is retried every tick; the plan's other results all end in a known word and no path to a post-delivery crash was found;
  - `wait` is kept after a delivery, so a reminder for a once-held item sorts ahead of new first pages and of other held items (ordering only; reminders are not capped);
  - a legacy entry with count above 0 and no `logged` that fails keeps `logged` true and is then never counted when delivered; a `page_log` of odd shape (string rows, a dict) already stopped every item in the pass before this change.
- Named follow-up from the review reader at f4c4120c2 (low, not protected-class): with `budget` counted as a try, a stuck claim plus a rest-pass `budget` landing inside the 60 s reclaim window can use the three tries before the claim becomes reclaimable, so that item waits the full 2 hours (before this change it retried on the next tick); the plain tick-only case is fine and the toy does not cover the mixed case.
