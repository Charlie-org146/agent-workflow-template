# Plan: flood-count-fix, the hourly flood cap counts only delivered pages and the oldest held page goes first

Files: skills/workflow-monitoring/scripts/page.py, skills/workflow-monitoring/scripts/page_text.py, dev/toy/test-flood-count.py, .loop/regression.tsv, .loop/regression-relevel.tsv
Lines: 90
Gates: package suite, the flood toy, private-name scan
Classes: none

## Facts (from the run on 11-30)

- page.py writes a `page_log` entry (`log_first`) when it RESERVES a first page, before the send; a refused or killed send leaves it. Six attempts at 22:40, undelivered under the old mail route, counted toward the cap of 6 an hour (`FLOOD`).
- An item the cap holds (`held a new item ... more than 6 first pages in an hour`) gets no state entry, so each tick it is "first" again; the `todo` sort ties on `last` (all 0) and keeps the check-in's text order, so newer items listed earlier go before items held longer.

## Change

1. Count delivered pages only: in `settle_one`, a first attempt whose result is not `ok` or `unknown` removes its own `page_log` entry (the one it wrote at reserve, matched by its time) and clears `logged`, so the next attempt is counted again when it is delivered. `FLOOD` stays 6; the question-priority rule and the housekeeping share (at most 4 of 6) stay.
2. Oldest held first: a cap-held item records when it was first held in `page_wait` (notified.json, keyed like `page`); the `todo` sort uses it after the question priority, so within a class the item held longest goes first. An entry is dropped when its item is reserved or after 24 hours.
3. A toy, dev/toy/test-flood-count.py (a local stub for the mail service, a temp repo, a temp flow file and a temp mail.env; no real mail, no real secret): (a) refused sends leave no `page_log` entry and do not hold later items; with delivery the cap still stops the 7th; (b) with one slot free, the item held longest goes first although a newer item is listed before it. Seen red first on today's page.py. A regression row.
4. Byte cap: page.py is 20,022 bytes of 20,480. If the change does not fit, `due` and `log_first` move unchanged into page_text.py (a pure move, named in the PR notes).

## Build rules

- BR-DELIVERED-ONLY: the only results that keep a `page_log` entry are `ok` and `unknown`; `refused`, `stop`, `stuck`, `budget`, `timeout`, `answered` and `sent` (sent elsewhere) remove it.
- BR-RECOUNT: an undelivered first attempt is counted again when it is finally delivered (its `logged` flag is cleared), and not counted twice.
- BR-OLDEST-FIRST: among items of the same class (question or housekeeping) the one held longest goes first; BR-FLOOD-PRIORITY (questions first, housekeeping at most 4 of 6) is unchanged.
- BR-FLOOD-VALUE: `FLOOD` is still 6 and the 7th first page in an hour is still held.
- BR-SCAN-HELD-KEPT: an item the private scan holds still counts (it is logged when held), as in #6012's toy; this goal does not change it.
- BR-NO-MAIL: the toy uses its local stub only; no secret or mail.env of the owner is read and no mail is sent.

Protected classes: none are touched (the recipient, the private-name scan and hold, the secrets and flow file and BOARD-4 are unchanged).
