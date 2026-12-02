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

## Dropped assertions, by name (C1343 B, C1362 B, C1401: the behaviour is intentionally gone)
Each is named in a comment in the refitted toy where its check stood. The deferred sections (Releases, Missed and slipped, Coming up) now print one fixed line and read no source; merged goals are left out of GOALS (done line 2); the check-in's task and goal tables are no longer read.
- test-email-hourly.py, "the checked-in tasks are grouped under the release of their task file, with their goals; none is No release; the coming-up lines follow": the Releases and Coming up sections are deferred.
- test-email-hourly.py, "the section counts are kept: one slipped goal, two release tasks, two coming up and two goals": Missed and slipped, Releases and Coming up are deferred (the goals count is kept in the live-sources toy).
- test-email-hourly.py, "a goal past its ETA is named under Missed and slipped": Missed and slipped is deferred (the past-ETA red mark in GOALS is kept).
- test-email-hourly.py, "a task line with a note in brackets is read as a task and its countdown is masked": `check_tasks` parsing of the check-in's Tasks section is no longer read.
- test-email-structure.py, "a check-in with 18 coming-up lines shows 15 and says '... 3 more' in the body and the attachment": Coming up is deferred.
- test-email-structure.py, "a release with 45 checked-in tasks lists 40 and says '... 5 more' in the body and the attachment": the Releases list is deferred; tasks no longer come from the check-in.
- test-email-structure.py, "a task with 30 goal lines shows six and '... 24 more' in the body and the attachment, and a change in the 30th changes the hash input": the checked-in task goal lines are no longer read.
- test-email-structure.py, "a left-time cell of many spaced durations is read in under two seconds": the check-in's `table()` parser is no longer used.
- test-email-templates.py (parts of kept titles): the "≈" half of "DONE5 a goal matched to a pull request only by text search is marked ≈; one not found is marked ❓" and the "≈" line of "DONE5 each kind is named in Unknown right now ...": the text-search match is not made by the new source (a goal's pull request comes from one gh answer); and the merged-run third of the next case: a merged goal is left out of GOALS.
The deferred-section checks above (the Releases and Coming up grouping, section counts, past-ETA under Missed and slipped, the 18 coming-up lines, the 45 tasks and 30 goal lines, the ≈ mark, `check_tasks` parsing) are written into the later goal's deliver-first line.

### Dropped assertions: the full list (C1362 B, C1401)
Eight assertions are dropped outright, found by comparing the check messages of the three refitted toys before and after (the list above names each with its reason). By toy: test-email-hourly.py four, test-email-structure.py four, test-email-templates.py none (only parts of kept titles, listed above). No other assertion is dropped, loosened or reworded.

### Overflow caps (C1401)
The two old overflow checks, "15 + 3 more" (18 coming-up lines show 15) and "6 + 24 more" (a task with 30 goal lines shows six), are among the dropped assertions: Coming up is deferred and the task's goal lines are no longer read, so those caps are not pinned by any toy. What the toys pin now is the owner-items cap: 15 owner items show 12 and say "... 3 more in the owner items" in the body and the attachment (test-email-structure.py; the old wording said "in the check-in"). Console approved this carrier diff (sha256 6a4c0b78ae7df6a662672ec05c90585a8045bb1cf33af8c0597b909ed313bbad) and the Mac red-proof under C1401.
