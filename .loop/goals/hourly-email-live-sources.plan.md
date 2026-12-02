# Plan: hourly-email-live-sources

Files: skills/workflow-monitoring/scripts/email_sources.py, skills/workflow-monitoring/scripts/email_model.py, skills/workflow-monitoring/scripts/hourly.py, skills/workflow-monitoring/scripts/page_text.py, skills/workflow-monitoring/scripts/plan_view.py, skills/workflow-monitoring/scripts/mail_html.py, skills/workflow-monitoring/templates/hourly.txt, skills/workflow-monitoring/templates/structure.txt, dev/toy/test-email-live-sources.py, .loop/regression.tsv, .loop/regression-relevel.tsv, docs/wiki/How-to-use-Monitoring.md
Lines: 520 (email_sources.py about 190, the toy about 230, email_model.py about -60 and +40, the rest small)
Gates: none (the owner's start was recorded by operation as start line 6c8e59; the hourly email is on hold: no sending changes)
Classes: private data

Design: .loop/goals/hourly-email-live-sources.design.md (this plan wins where they differ).

## Checked against the code (63269c7f0)
- `email_model.build(text, now, root, test, since)`, `section`, `table`, `check_tasks`, `release_lines`, `goals_of`, `needs_rows`, `merged`, `view`, `lines`, `hourly` exist. `build` takes Needs you from `section(text, "Needs you")`, goals from `table(text)`, tasks from `check_tasks` and `release_lines` (the check-in text) and runs from `lb.load(root)` (every `.loop/runs/*.json` not retired). `email_model.py` is 19,766 bytes: no new code goes in it; it only shrinks.
- Liveness already exists: `machines.live(run, taken, at, cfg)` (a running run needs a slot and a recent word: `graph.silent_for` against `graph.silent_limit`), `graph.merged(run)`, `board_status.github_state(url, cwd)` (MERGED, CLOSED or OPEN, empty on doubt) and `board_status.pr_states`. email_sources.py reuses them; it adds no second definition of "live".
- Owner items: `plan_view.asks` reads `owner-words.tsv` (today's asks, `None` when not readable). The console's open-items file is a different source and is read only by the new reader, from a config key.
- Other machines: a run carries `machine` and `pod`; `graph.foreign(state)` is true for another pod's record outside a worker. `lb.load` reads only this repo's `.loop/runs`. NOT CHECKED, a gate in build step 1: where another machine's records are when the email is built. If none is readable here, GOALS lists this machine's live records and names the machines it could not read (done line 5); done line 3 is then proven on a fixture with a foreign-machine record, and the PENDING below says so.

## Build steps (ordered)
1. Read where other machines' run records reach this repo (`graph.py` pod, `machines.py`); write the finding in the PR notes. If a synced source exists, `email_sources.records(root)` reads it; if not, it reads `.loop/runs` and returns the unread machines in its error line.
2. email_sources.py (new, under 20,000 bytes, only modules email_model already imports): `owner_items(root, cfg)`: the config key `owner_items_path` (absent: `(None, "owner's open-items file is not configured")`; unreadable: `(None, "owner's open-items file is not readable here")`), parses `N. {repo} {release} · {task} · {goal}: … Type in {session}: …` lines into rows; `tasks(root)` over `board_tasks.task_rows` and `plan_view.view` items; `goals(root, now, cfg)`: records via step 1, each classified once by `state_of(run, pr_state, now)`: running only if `machines.live` is true, its pull request is not MERGED or CLOSED, and it is not older than its ETA by `STALE_AFTER` (2 x the ETA); else `merged` (listed under MERGED TODAY, not here), or `not running (paused, stopped or stale)`, or left out when retired or merged on an earlier day; each row has machine and worker; `merged(root, now)` (moved from email_model: same `gh pr list`, same 10 s limit, `None` on no answer). Every reader returns `(rows, error)`; none keeps an earlier read.
3. email_model.py: `build` calls the readers and assembles. It keeps the header line (`head`, pool, ram) from the check-in text, which is not a section. Its Needs you, Tasks, Goals, Coming up and Merged sections no longer read the text. A reader's `error` becomes the section's only line (`NEEDS YOU: <error>`), never a dash, never a fallback. `view()` keeps hashing only data fields. The bytes it loses (about 3,000) go to email_sources.py.
4. hourly.py, page_text.py, plan_view.py, mail_html.py, templates/hourly.txt, templates/structure.txt: only what the new model needs (call sites, the error line in the section layout, the machine and worker cell, the section names). hourly.py's private-name scan, hold, send and retry code is not edited (a diff check: the `leak(`, `gate.` and `notify.say("hourly email held` lines are unchanged).
5. dev/toy/test-email-live-sources.py (new): a fixture repo built by the toy (runs, tasks, an owner-items file the toy writes, a `gh` stub through `LOOP_HOURLY_GH`, a foreign-machine run record). Cases: each section's one source (an item only in the check-in text never shows); a merged, closed, paused, stopped and over-ETA goal is never listed as running, once under its real state; a foreign-machine goal shows machine and worker; the full plain-text body for the fixed state is byte-identical to a pinned file across two runs; an unreadable source prints its named line and no old data; the private scan holds a fixture secret and a bare line. The toy is seen red on 63269c7f0's code (a worktree of that commit) and green after.
6. regression.tsv: one row `hourly-live-sources` (level land, `python3 dev/toy/test-email-live-sources.py`, goal ref `hourly-email-live-sources:1`), 8 columns; regression-relevel.tsv: its level row. The build checks the column counts and that `git diff` shows no whole-file rewrite.
7. docs/wiki/How-to-use-Monitoring.md: the Hourly email bullet states each section's one source and the not-readable line.
8. The existing toys (`test-email-hourly.py`, `-templates.py`, `-structure.py`, `-page.py`) run unchanged and must pass. If one fails because a section's text legitimately changed, stop and send the diff to operation (rule 7). No test is loosened.

## Tests per done line
1. Toy case "one source per section" plus an ast check that email_model.py and email_sources.py never read the check-in `text` for a section (red: restore `section(text, "Needs you")`).
2. Toy cases for merged, closed, paused, stopped and over-ETA (red: drop the PR-state check).
3. Toy case with a foreign-machine record (red: drop the machine cell).
4. The pinned plain-text body, run twice (red on 63269c7f0; green after).
5. Toy cases per unreadable source (red: let a reader return the last read).
6. The private-scan toy case, and the unchanged-lines diff check of step 4.
7. The docs check (`docs.py check`), the existing toys unchanged, the row column and size checks.

## What could break
- email_model.py's 20,000-byte cap (the size tests): measured after each edit; it must end smaller than it began.
- The byte-identical body: row and key order must be sorted in the readers; the toy pins it.
- A goal wrongly shown not running (a slow ETA): `STALE_AFTER` is generous (2 x ETA) and the state is named, never hidden.
- `gh` unreachable: merged and PR states come back empty; goals then show their record state only and the unknown line names `gh`.
- The existing hourly toys pin old section text: they run unchanged; a legitimate text change goes to operation.

## Out of scope
Any sending, the schedule, the mail address, the private-name list and its scan, the page email, the board and check-in, and changing any existing test.
