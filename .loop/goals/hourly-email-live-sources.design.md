# Design: hourly-email-live-sources

Goal notes (owner approval template o380, size medium, the hourly email stays on hold: this goal changes no sending).

## Problem
At 63269c7f0 `email_model.build` takes its sections from the check-in text (`section(text, "Needs you")`, the Tasks and Coming up lines, the goals table) and from the local run records (`live_board.load`: every `.loop/runs/*.json` not retired, 134 of 442 stale "running"). So a section shows what the last check-in said, and a goal whose pull request merged or closed, or whose record was paused or left behind, still shows as running. A section whose source is gone prints a dash or an old line instead of saying so.

## Two approaches
A. Patch `build` in place: filter stale runs, read the pull request state for each, add a machine and worker cell, keep reading the check-in text for the Needs you and Tasks lines.
 - Cost: small diff. Risk: done line 1 fails (a section still reads the check-in text); `email_model.py` is 19,766 of 20,000 bytes, so the patch cannot grow it.
B. One reader per section in a new `email_sources.py`, and `build` only assembles. Each reader returns `(rows, error)`; `error` is a short phrase naming the source ("owner's open items not readable"). `build` never falls back: an error prints one line under the heading, by name.
 - Cost: a new file and a rewiring of `build` (its call sites in `hourly.py`, `page_text.py`). Risk: the byte-identical body (done line 4) must hold across the move; the toy pins it.

Chosen: B. It is the only one that meets done lines 1 and 5, and the size cap forces a new file anyway.

## The one source per section (done line 1)
- NEEDS YOU: the owner's open items, from the console's file, one item per line: `N. {repo} {release} · {task} · {goal}: … Type in {session}: …`. The file lives on the Mac. Its path is a config key (default none), never a literal in code, docs or the toy; the toy writes its own fixture file. A missing or unreadable file prints `NEEDS YOU: the owner's open-items file is not readable here`.
- TASKS: the task table (`board_tasks.task_rows` over `.loop/tasks`, `plan_view.view` items). Rank, blocked-by and blocks come from its `Depends on` and `Priority` lines.
- GOALS: running goals from every machine's live records: the run files each machine writes (`machine`, `worker`, `step`, ETA). A record counts only if it is live (below). Machines whose records are not readable here are named in one line (done line 5).
- MERGED TODAY: `gh pr list --state merged` (already so; keep the 10 s timeout and the `None` on no answer, which prints `gh did not answer`).
- WHAT BLOCKS WHAT: the task table's links (`blocks` and `by`), the same table as TASKS.
- The check-in text is read by no section; `build` loses its `text` parameter for the sections (`head`, pool and ram stay from the check-in header, which is not a section).

## Live, and the real state (done line 2)
A run is listed as running only if all hold: status is running; its pull request, when it has one, is open (merged and closed ones are looked up in the same `gh pr list --state all` call, one call); not paused or stopped; and its record is not older than its ETA by a set limit (`STALE_AFTER`, default 2 × the ETA, in `email_sources.py`). Otherwise it is listed once under its real state (merged goes to MERGED TODAY; paused, stopped and stale go under one `not running` line with the state) or, for a merged one that is not today's, left out. Retired runs stay out, as now.

## Machines (done line 3)
Each row already prints `machine · worker` from the run's `machine` and `worker_of`. The change is the source: the reader takes every machine's run records the repo has (the same `.loop/runs` set the board draws, plus the other machine's records the monitoring pod already syncs), so a goal running on the other machine appears with its machine and worker instead of only a local copy. Open question 2.

## Byte-identical body (done line 4)
`view()` and `lines()` are already free of clock-derived values. The new toy `dev/toy/test-email-live-sources.py` builds a fixed state (a fixture repo with runs, tasks, an owner-items file and a `gh` stub via `LOOP_HOURLY_GH`), renders the full plain-text body twice and compares the bytes with a pinned expected body. It is seen red on 63269c7f0's code (the check-in text and the stale records still show) and green after.

## Unreadable source (done line 5)
Each reader returns `(rows, None)` or `([], "<source> not readable: <why in a word>")`. `lines()` prints the second as the section's only line. No reader keeps a copy of an earlier good read.

## Private scan and hold (done line 6)
`hourly.py`'s scan, hold and send are untouched. The new rows go through the same `units` the scan reads; the toy runs the scan over its fixture body, and a path, token or secret in a fixture row is held as before.

## Docs and checks (done line 7)
The docs page that names the email's sections is the Hourly email bullet of `docs/wiki/How-to-use-Monitoring.md`; it states each section's one source. The existing toys (`test-email-hourly.py`, `-templates.py`, `-structure.py`, `-page.py`) are not edited; if one must change, that is rule 7: to operation first. `.loop/regression.tsv` gets one row for the new toy.

## Open questions (recommended answer taken)
1. The stale limit: recommended 2 × the goal's ETA. 
2. Whether the other machine's records are all in this repo's `.loop/runs` at send time (the pod sync) or only some: recommended, name the machines whose records were not read (done line 5) rather than guess.
3. The open-items file path: recommended a `config.json` key `owner_items_path`, absent on a machine without the file.
