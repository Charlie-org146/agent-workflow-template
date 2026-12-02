<!-- workflow-docs -->
# How to use Monitoring

## What it's for

One session governs many goals at once and shows a live board of what's running and what needs you, and each check-in draws live goals with their time left and waits, with this machine's status. New mail events share a send budget across machines; a deferred event retries on a later check-in.

### What's delivered

| Component | Kind | What it is | How a user uses it |
|---|---|---|---|
| `workflow-monitoring` | Skill | One session governs many goals and shows what is running and what needs you. | Say "Run the operation session" or "Where do things stand?". |
| `board.py` | Command | The operation session's progress board and the list of repos it follows. | `python3 skills/workflow-monitoring/scripts/board.py repos list`. |
| `checkin.py` | Command | Prints the check-in: the machine, every session, the dependency map and what needs you. | `python3 skills/workflow-monitoring/scripts/checkin.py`. |
| `session_budget.py` | Command | Prints the check-in's Sessions lines from the saved readings: a session past its context line (`500k` governor, `600k` worker) is told to snapshot and compact, one past `2` times its role's usual tokens per hour is flagged and goes on, and a weekly use ahead of its pace names the top three sessions. | `python3 skills/workflow-monitoring/scripts/session_budget.py`. |
| `monitor.py plan` | Command | Plans the backlog into releases with an ETA, budget, machine and agent for each goal, and sends the owner one plan to approve. | `python3 skills/workflow-monitoring/scripts/monitor.py plan --check`, then `plan approve --owner-record ID`. |

### System diagram

```text
[Skill: workflow-monitoring | the operation session] --the live board and the repos it follows--> [Command: board.py | the operation session]
[Command: board.py | the operation session] --every goal and session--> [Command: checkin.py | the operation session]
[Command: checkin.py | the operation session] --machine, sessions, dependency map, what waits on you--> (the owner)
[Skill: workflow-monitoring | the operation session] --plans the backlog into releases--> [Command: monitor.py plan | the operation session] --one plan to approve--> (the owner)

Legend: a box is Kind, Component and where it runs; --text--> a flow of data or control; (text) a part outside the table.
```

## How to reach or run it

Say these to the agent in the operation session; each feature page has the exact commands.

See where things stand, or pick up a failed goal:

```text
/workflow-monitoring report
/workflow-monitoring dashboard
/workflow-monitoring resume <slug>
```

`mend` and `resume_on_limit` in `.loop/config.json` let `watch` give a failed goal one fresh agent, and continue after a
usage limit. Both are off until you turn them on. Background agents need the tools you allow in `agent_command`.

Run the operation session with one command. It plans queued goals as a dependency graph (`depends-on` on a queue line,
at most `parallel` workers at once, no waiting for shared files), starts every goal whose dependencies are merged, watches
the workers, updates the board and prints the full live board on the cadence (30 minutes by default), or at once when a worker reports:

```text
/workflow-monitoring operate
/workflow-monitoring send <slug> "<answer or follow-up>"
```

A goal merges the latest base branch before its pull request and reruns its checks if that changed anything; only a real
conflict costs it a try. Goal steps refuse outside a worker.

The pieces it runs, if you want them by hand, are asked in plain words (see `skills/workflow-monitoring/references/commands.md`):

```text
"update the board and print what changed"
"draw the board page"
"set the check-in cadence to 30 minutes"
"follow the goals in ../other-repo"
/workflow-monitoring go "<goal>" --done "<line>"
```

Updating the board writes `board.json` and prints what changed; drawing the page then makes `board.html` and
`board-artifact.html` from it.

An operation session only assigns, watches and reports. It puts goals in a named batch, `start` begins one worker for
each goal, each worker runs its own loop to the end, and each sends its result (merged, failed or waiting, with the pull
request) back as a prompt message that the board shows. A check-in prints the live board: Issues, Running goals,
Queued goals, Dependencies, Finish:

```text
"add a goal to the nightly batch: <goal>, done when <line>"
"start the nightly batch"
"show the nightly batch status"
```

| You say | What happens |
|---|---|
| "Adopt my recent GitHub repos" | Your repos are listed by last push, private ones included; the ones you choose are cloned into one folder, followed and set up or updated, each ending with its template version. |
| "Run the operation session" | Every ready goal gets its own worker session, and the full live board prints now and at each check-in, or sooner when a worker reports. |
| "Start a goal to add result caching, done when repeat searches are served from the cache" | The goal is queued and starts in its own worker as soon as a slot is free. |
| "Where do things stand?" | You get the live board: Issues first, then running goals with progress and time left, queued goals, dependencies and one finish time. |
| "Tell the caching worker to keep the old cache format" | Your answer reaches that worker session as a message. |
| "How much did the operation session spend?" | `<git common dir>/loop/op-tokens.tsv` holds one row per check-in with its context and the tokens spent under scheduled, peer, human and hook-retry. A scheduled check-in with nothing new is skipped by a prompt hook and logged in `quiet.log`. |
| "Which session spends the most?" | The check-in's Sessions lines and the board's Sessions view show each session's context and tokens per hour against its budget; an estimate shows its share of the account's weekly use, such as `~10% of weekly (estimate, by turns)`, and is marked as one (`no figure` only when no turns are recorded), and without a reset time the weekly line says `pace unknown: no reset given`. |
| "Start an operation session on this machine" | `operate.py start` prints the readiness table (session tool, workers mode, skills, hooks, memory, pool), each row ok or with its fix; no goal starts. `operate.py timer` then shows the check-in timer for your yes. |
| "Queue a goal under the Delivery page" | `batch.py add NAME --goal "..." --done "..." --feature Delivery` stores the page, so the check-in groups the goal there instead of under "no feature". |
| "Resume the failed caching goal" | A failed or stopped goal gets a new worker; any other goal is refused. |
| "Clean up merged branches, list them first" | You see the merged goal branches that would go; once you say so, they are deleted locally. |

Notification subprocesses use the same noninteractive prompt settings as delivery commands.

Each requirement and how it is delivered:


### Skill: workflow-monitoring
- **Say:** "Run the operation session"
- **Command:** `/workflow-monitoring operate`
- **Pool ghosts:** `pool.py reconcile [--app-list FILE]` drops the `local_` pool ids the app no longer has; FILE is `{"at": ISO, "ids": [...]}` (or a bare list) of the app's sessions, archived ones included, written by the operation session (default `loop/app-live.json`). Other ids (`bg-…`, a page name) are reported as not checked and kept. A missing or empty list is refused, the app is never touched, and health shows the ghost count as one row.
- **Restart-safe tick:** `mailbox.py install` writes the launch agent (every 40 s: `page.py tick`, which pages from the run records at once; the watcher jobs in `loop/watchers/`, the board page and the full `checkin.py` run apart, at most every 5 minutes; it starts no goal); `mailbox.py watch ID --pr N [--arm --head SHA]` leaves a job the tick resumes once (`--arm` only from the operation session, ID the goal's slug and SHA the head to merge: a green job at that head runs `merge.py ID --go-head SHA` once; another head waits). It never loads the agent: the owner runs the `launchctl bootstrap` line it prints. `mailbox.py uninstall` removes the plist.
- **Page and reminders:** `page.py` mails one page for each item that waits on the owner (a question a goal asks, a merge waiting on review, a stalled, silent or held goal, from the run records; every other Needs you line from the full check-in) on the first tick that sees it (goal, task, question, options with a recommendation, the line to type, at most 5 lines of background), a reminder after 2 hours, at most 3 mails per item, none once answered; a page the private-name scan or a leak check refuses is replaced by a bare page that names no goal, or held and retried. Mail goes only to the address in `mail.env`, and only when `notify_email` is true in the owner's own flow file.
- **Hourly email:** once per hour the slow pass (`hourly.py`, apart from the page tick) mails the whole picture to the same address in `mail.env`. The body is plain text that reads on a phone (at most 60 columns, one entry per table row) under emoji headings in the approved order: 🔥 critical path, ⚠️ needs you, 🔗 what blocks what, 📋 tasks (by release, with a progress bar, the 🔥 rank, blocked by and blocks), 🎯 goals (status mark, repo, machine and worker, step, bar, ETA), ✅ merged today and ❓ unknown right now (a ≈ marks a pull request found only by a text search, a ❓ one not found, a dash a cell with no source), then the five sections you ruled in: today you asked for (from the repo's own owner records, `unknown here` on a machine without them), missed and slipped, later v1.2.0, no task number yet, and releases and coming up. Each section reads its one live source (`email_sources.py`), never the check-in text, which gives only the header line: needs you reads the owner's open items, the file the environment variable `LOOP_OWNER_ITEMS` names (machine-local, never in tracked config; only the items whose `{repo}` field is this repo's folder name are listed; unset or unreadable prints `the owner's open-items file is not readable here`, an empty file `(none)`, and the subject's "N need you" counts these rows); tasks, the critical path and what blocks what read the task table and the task table's links (`.loop/tasks` with `.loop/plan.md`; unreadable prints `the task table is not readable here`); goals read the live run records of every machine: this machine's run records (unreadable prints `this machine's run records are not readable here`) and, only with `machine_sync` on, the other machines' snapshots this repo holds as local `refs/loop/snapshot/*` refs, each goal with its machine and worker (a snapshot older than six times `silent_minutes`, three hours by default, or one written by older code names that machine not readable; sync off or no snapshot prints `other machines' records not readable here (sync off or no answer)`); merged today reads merged pull requests from the same one `gh pr list --state all` answer (no answer prints `(not read: gh did not answer)`). A goal is listed as running only when its record says running, its worker spoke within `silent_minutes`, it is not paused, its pull request (if any) is open and its active minutes are within `email_stale_after` times its ETA (a repo setting in `.loop/config.json`, default 2; a goal with no ETA is judged by silence alone; past its ETA but within that limit it stays, marked 🔴); any other goal is listed once on a `not running:` line with its state, or left out once merged. Missed and slipped and releases and coming up have no live source yet and print `not yet from a live source (later goal)` (a missed hour is still named above it). The full tables are attached as `hourly-email.html`. Each email's layout is in `templates/hourly.txt` and `templates/page.txt` and its sections, columns and marks in `templates/structure.txt`; the tasks come from `.loop/plan.md` and the `- Depends on:` and `- Priority:` lines of the task files, and `goal.py new --task N` records a goal's task. The page email is the same: a field table (goal, task, repo, waiting, blocks, reminder), an options table with the recommended mark, and the same attached HTML. Both mails go only to `mail.env`'s address after the private-name scan and the secret check ran on the subject, the body, the HTML and the attachment; a refused or unscannable mail is replaced by one held line and nothing is attached. An hour whose data did not change (times that merely moved on do not count) is one line, unless a section prints a not-readable line: then the full email goes again. A failed send, with its attachment, is retried once and never turns into a mail without it; a missed hour is named in the next email.
- **Progress and mail:** the watch loop's step-change printer (`tell`) lives in `review_view.py` (moved out of `watch.py` to keep that script under its size cap); it sends one mail per later-class question, keyed by the goal and the item.

### Command: board.py
- **Command:** `python3 skills/workflow-monitoring/scripts/board.py repos list`, or `repos adopt [OWNER/NAME ...]`
- **Dry run:** `repos list` only lists; nothing is changed until `repos adopt` is given repos.
- **Reads:** `~/.workflow-loop/repos` and your recent GitHub repos.
- **Writes:** `repos adopt` clones, follows and sets up the named repos.
- **Exit codes:** 0 when it lists or adopts; nonzero with a refusal line.

### Command: checkin.py
- **Command:** `python3 skills/workflow-monitoring/scripts/checkin.py [--since ISO]`
- **Dry run:** none needed: it is read-only.
- **Reads:** the run records, the queue, the session pool and the followed repos.
- **Writes:** nothing.
- **Exit codes:** 0 after it prints.

### Command: monitor.py plan
- **Command:** `python3 skills/workflow-monitoring/scripts/monitor.py plan [--machines pc=GB,mac=GB] [--peer-plan FILE] [--first-release vX.Y] [--check]`, then `plan approve --owner-record ID [SLUG key=value ...]`
- **Dry run:** `plan` is the dry run: it prints the plan and starts nothing; only `plan approve` writes the queue.
- **Reads:** the queue, the run records, the session pool, the settings, the other machine's plan file and `agents.json`.
- **Writes:** `plan-round.json` under the git folder's `loop/`; `plan approve` also the release, machine and agent on each queue line.
- **Exit codes:** 0 after it prints; non-zero when `plan approve` refuses (no pending plan, no owner-words record, unknown slug).

## URLs and deployments

- Wiki: [Monitoring](https://github.com/jcl2018/agent-workflow-template/wiki/Monitoring)
- Milestone: [Monitoring](https://github.com/jcl2018/agent-workflow-template/milestone/6)
- Releases: https://github.com/jcl2018/agent-workflow-template/releases

## Links

- PRD page: [Monitoring](Monitoring)
- Backlog: [Backlog: Monitoring](https://github.com/jcl2018/agent-workflow-template/milestones)

<!-- kept machine-email-phone@9a67a8ff -->


<!-- kept plan-red-team-core@6edef587 -->

<!-- kept slot-hold-release@75f0feff -->
