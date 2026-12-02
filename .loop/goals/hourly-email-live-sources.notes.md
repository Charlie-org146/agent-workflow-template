# PR notes: hourly-email-live-sources

## What changed
The hourly email builds NEEDS YOU, TASKS, GOALS, MERGED TODAY and WHAT BLOCKS WHAT from one live source each (`email_sources.py`), never from the check-in text (the check-in's first line stays as the header). Releases, Missed and slipped and Coming up keep their headings and print one line: `not yet from a live source (later goal)`; the later goal is filed as deliver-first line `hourly-email-live-sources-later-1` on the release's deliver-first issue (#5906). A section whose source cannot be read says so by name; no section falls back to stale data. `email_model.py` shrank (19,483 to 14,771 bytes); the snapshot code moved from `machines.py` into `machines_snapshot.py` with no behaviour change, and the snapshot gained worker, ETA, hold, last-word and active-minutes fields.

## Sources
- NEEDS YOU: the owner's open-items file named by `LOOP_OWNER_ITEMS` (machine-local; unset or unreadable: the named line; an empty file: `(none)`), filtered to this repo by the `{repo}` field matching the repo's folder name.
- TASKS and WHAT BLOCKS WHAT: the task table.
- GOALS: run records of this machine plus the other machines' snapshots (local `refs/loop/snapshot/*`, never fetched by the email), with machine, worker, step and ETA.
- MERGED TODAY and pull request states: one `gh pr list --state all` call.
- `email_stale_after` (repo setting, default 2): a running goal older than that many times its ETA is not listed as running.

## Builder's choices (operation-top: fine)
- With machine sync off the fixed GOALS line prints, but the one-line "nothing changed" is not blocked by it (otherwise every repo without sync would lose its quiet hour). Any other section error does block it (the G5 line).
- A goal past its ETA keeps its red row but is not counted as "moving" in the subject.
- "No email went for N hour(s)" still shows above the deferred Missed and slipped line.
- One `gh` call is kept; `goals()` and `merged()` take its answer.
- The snapshot toy runs from the repo top (machines.py resolves `.git` against the working folder; kept as it was).
- `hourly.py` has one changed line: the shortcut is not taken while a section has an error line. Its scan, hold, send and retry lines are pinned by content in the new toy.

## Tests
- New: `dev/toy/test-email-live-sources.py` (red on 63269c7f0 for the real cause, green after) and `dev/toy/test-machines-snapshot.py`; rows `hourly-live-sources` and `machines-snapshot-roundtrip`.
- The three existing hourly toys are refitted under rule 7 (C1297): every assertion keeps its meaning and PASS title; the refits need a Mac or Linux run (they are `windows: skip`).

## Not in this goal
The 16:03 email's shape defects (60-column wrap, subject and pool count agreement, NEEDS YOU blocks and ETA cells, the TASKS fallback) go to a separate goal.
