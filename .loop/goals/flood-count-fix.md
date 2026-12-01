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
- A pure move, named: `due` and `log_first` (with `EVERY` and `HELD`) moved unchanged from page.py into page_text.py for the byte cap (page.py is 20,333 of 20,480 bytes); the one change inside `due` is that an entry holding only `wait` is "first". Files outside the goal's Touches: page_text.py and .loop/regression-relevel.tsv (rows added by the tool).
- Toy dev/toy/test-flood-count.py: red first on the page.py before the fix (4 of its 7 checks fail: 6 rows left by refused attempts, 6 of 8 tried, a refused page removes a delivered page's row, the newer item goes first), green after. Two regression rows (flood-count-delivered, flood-count-oldest) each seen red through `regression.py red`. The email-page toy (104 PASS), email-notify, email-hourly, relock and restart-tick toys pass; test-stale-code-page.py has 3 FAILs that also fail on origin/main.
- A scan-held page still counts toward the cap (#6012's toy asserts it); this goal does not change that.
- Named follow-ups (not fixed here): a run killed or cut between reserve and settle leaves its row counted until it ages out (stale() resets the entry; no worse than before); `budget` and `timeout` results are not counted as tries, so a hung mail service can still be retried every 40 s tick (as before, and now without the row; the plan's BR-RETRY-BOUND has no toy and is not built); the held-since time of an item the pass never reaches before its 5 s start limit is recorded only when it is next reached.
