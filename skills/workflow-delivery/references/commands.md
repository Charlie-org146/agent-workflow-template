# Delivery: commands and flows

Moved from the wiki page, which is now only a summary, criteria and tests.

## Commands

- `go "<goal>" --done "<line>" ... [--touches "<file,file>"]`: freezes the done lines and runs the goal through the
  flow. In an interactive session it hands off to [Monitoring](Monitoring), so the governing session never builds.

### The flow

Freeze, then idea, plan, build, review, qa, ship, pull request and release. Review is the only gate. Each step can be mapped to a skill in the private flow file, under `suite` (the default) or `steps` (an override for one step). The chart
under `go` shows it.

A step mapped to `built-in` runs delivery's own routine, from the section in this file, `## The built-in flow`, instead of a skill, so the
package runs with no suite of your own; setup fills a never-configured suite with `built-in` (the private flow file is
machine-wide, so one setup run makes goals runnable in every repo on that machine). A named skill needs the flow's
probe; a headless step needs its `command`; an in-session step needs neither. The first `flow.py` call checks every
mapped step for the mode it will run in and refuses with the whole list before any step starts.

| Code | Means | Fix |
|---|---|---|
| `FLOW_UNRUNNABLE` | a mapped step can't run in this mode: a named skill with no probe, or a headless step with no command | add `probe` and `command` to the flow file, or map those steps to `built-in` |
| `FLOW_SECTION_MISSING` | `references/commands.md` has no section for a built-in step | reinstall workflow-delivery |

A goal whose change makes `.loop/START.md` or a marked agent block stale (a PRD page's Problem, a setting) runs
`docs.py audit` (or `entry.py write`) in build and commits the result. A merge conflict in `.loop/START.md` or in a
marked block is resolved by taking either side, running `entry.py write`, and committing.

### Done lines

Done lines are frozen when the goal starts. A wrong one needs a new goal. Write each one so a test, or what a
person can see, proves it before the pull request.

A goal may also carry two lists in its body, `## In this goal` and `## Not in this goal` (`goal.py new --in ITEM --not-in ITEM`, both
given, never on line 1). They are the task's lists the goal works inside. Paste each item whole and as written from the task's brief
(whitespace collapses over ASCII space and tab, a final period is dropped, case and punctuation count, a non-breaking space never
matches): every In item must be one of the brief's "In this task" items, and every "Not in this task" item must appear in the
goal's Not-in list (the refusal prints the line to paste). A goal that lists nothing freezes as before.

### Goal steps

```text
new SLUG --here --goal TEXT --done LINE [--touches A,B] [--release R] [--task N]
queue SLUG --goal TEXT --done LINE [--touches A,B] [--depends-on A,B]
flow SLUG STEP [--note TEXT] [--again]
record SLUG STEP --file REPLY
step SLUG NAME [--note TEXT] [--tokens N]
pr SLUG
wait SLUG --ask TEXT --words W [--words W]
answer SLUG
finding SLUG TEXT
resume SLUG --why TEXT [--by WHO]
touches SLUG --add PATH --why TEXT
set SLUG [--depth full|condensed] [--bump minor|major] [--budget-minutes N] [--budget-tokens N] [--eta-extend N]
        [--eta-choice ship|defer] [--preflight recommended|ID=ANSWER,...] [--owner-record ID] --why TEXT
show SLUG
```

A background agent runs `flow` for the idea and plan steps, builds, fills in `## Verify by hand`, then runs the review, qa and
ship steps, and ends with `pr` and the release step. `flow` starts a step detached and
prints `RUNNING` until it ends, then a `NEXT` line naming `record`. `record` refuses a reply that `flow` didn't produce.
A failed step costs a try, and so does a background run's reply with no `STEP:` line (the run may have crashed); a lane that
ended with no exit status (LANE_DIED, killed from outside) does not, up to 3 per goal, and `resume` gives them back. After 3 it
files a finding in `.loop/findings.md` and stops with exit code 3. A refusal that changes nothing costs no try: it prints
`REFUSED (no try used): ... Fix: ... (CODE)` and `NEXT:`, exits 2, keeps the step's reply and run marker, and the goal keeps
running. That covers a session reply with no `STEP:` line, a step refused for its depth (no `DEPTH:` line, condensed under
`review_depth` full, a missing `full_markers` string), a reply `flow` didn't produce, and the qa lane not passed on HEAD.
Five refusals in a row leave a note on the board; ten put the goal in waiting for the owner. A format rule binds only steps started after it landed: each step records
the rule ids known when it started (`guards.py known` prints them), and a refusal names the rule and the release that
added it. A malformed `full_markers` in the flow file isn't the worker's slip: the goal waits for the owner. While a goal
waits, `record` and `pr` refuse (`WAITING_OWNER`). `pr` refuses until every step is done
or skipped with a reason, and until the issue or finding the goal fixes has a defect test seen failing and passing; its body lists each step's result. With `pr_bumps_version` on, it first moves the last number
of the version file once, unless the branch already changed it.

### Stage charts

Amber marks where the command stops for the owner. [Home](Home) says what each status means. "Toy test" means a throwaway repo with stand-ins for GitHub and for the skills.

#### `go`

```mermaid
flowchart TD
  a["Done lines given or shown to the owner"]
  b["Hand to Monitoring go"]
  c["Idea skill shapes the design"]
  d["Plan skill reviews it into a plan"]
  e["Build"]
  g["Review skill"]
  h["Test skill"]
  i["Ship skill, which never pushes"]
  j["Open pull request"]
  w{{"A decision only the owner can make waits"}}
  o{{"Owner reviews the pull request"}}
  s{{"Stopped after 3 failed tries, finding filed"}}
  a --> b
  b --> c
  c --> d
  d --> e
  e --> g
  g --> h
  h --> i
  i --> j
  j --> o
  c -.-> w
  d -.-> w
  g -.-> w
  i -.-> w
  g -->|fails 3 times| s
  classDef owner fill:#fde68a,stroke:#b45309,color:#1f2937
  class w,o,s owner
```

Status: built and proven: Done lines given or shown to the owner; Hand to Monitoring go; Build; Open pull request; Owner reviews the pull request; Stopped after 3 failed tries, finding filed. Built only: Idea skill shapes the design; Plan skill reviews it into a plan; Review skill; Test skill; Ship skill, which never pushes; A decision only the owner can make waits. Planned: none.
Stops for the owner: A decision only the owner can make waits; Owner reviews the pull request; Stopped after 3 failed tries, finding filed.
Proof: toy tests with stand-in skills prove the order, the waits and the stops. One real goal on a toy repo ran the idea step with the real skill, unattended, in about 75 seconds, then waited for the owner's approval of the design, as it should. The steps after it haven't run for real.

#### `new`

```mermaid
flowchart LR
  a["Refuse without --here, a done line or a skill flow"]
  b["Write the goal file and branch"]
  c["Freeze the done lines"]
  a --> b
  b --> c
```

Status: built and proven: Refuse without --here, a done line or a skill flow; Write the goal file and branch; Freeze the done lines. Built only: none. Planned: none.
Stops for the owner: none.
Proof: toy tests. A background agent skips this command, so real goals freeze through Monitoring.

`--in` and `--not-in` (repeatable, both or neither): when a task file lists the goal and carries a `Brief:` line, the freeze checks the
lists against that brief and refuses naming the first item beyond it, before any branch exists; a missing briefs copy, section or sha
also refuses (the copy is kept on the machine that freezes). A goal added to a task AFTER its freeze, with lists beyond the brief, is
stopped only at start (a known gap, C1513). The lists' text is hashed into the goal's run state as `lists_sha`; an edit after the
freeze, or a goal frozen without lists, gets the typed start. Goals started through Monitoring `go` carry no lists.

#### `task-issue`

`task_issue.py open FILE --task N --title TITLE --owner-record ID [--repo OWNER/NAME]` opens one GitHub issue from the approved briefs
file (`## <repo>, milestone <v>` sections holding `### N. Title` tasks). Only a `## Template, milestone <v>` section opens: the issue's
title is TITLE (it must equal the heading's), its body the section's lines after the heading to the next `## ` or `### ` line, its
milestone the section's. Every check runs before any `gh` call: the briefs file is at most 200,000 bytes with no BOM and no CR, the
superseded copy (sha256 starting 910836ef) is refused, the title and body pass the private-name scan (no names list is never clean),
and the owner's row passes. The row is ONE row of the ledger written as the owner's own words (`sessions.py owner-words --from owner`:
its writer is `operation`, `operation-mac` or `operation-pc`), not a console record, naming `task-N` and a `sha256:` of 16 or more hex
digits of FILE. The writer column is the only proof: any process that can set the operation session could write such a row. The
same row also approves the starts of goals inside the brief once the question-free start is turned on (it is OFF: the line
`BRIEF_STARTS = False` in `task_record.py`, decided only from `refs/remotes/origin/main`'s committed text, never from a checkout or a
config). A closed, edited or never-opened issue changes nothing at start. The repo is origin's (github.com only), printed to stderr; the
milestone must exist; one exact-title duplicate check (any state, fewer than 1000 issues, sequential only: a deleted or renamed issue
lets the same row open again). Every `gh` and `git` call times out after 60 seconds. A failed or killed create may have made the
issue: look before a rerun. The first line on stdout is the issue URL.

Status: built and proven: the owner-row, section, private-name, milestone and duplicate checks; the issue is created once. Built only: none. Planned: none.
Stops for the owner: the owner's typed row, and the first use on the public repo (a Verify step).
Proof: `dev/toy/test-task-issue.py issue` with a fake `gh`; no network.

#### `queue`

```mermaid
flowchart LR
  a["Refuse a duplicate, a bad line or no skill flow"]
  b["Add one line to the queue"]
  a --> b
```

Status: built and proven: Refuse a duplicate, a bad line or no skill flow; Add one line to the queue. Built only: none. Planned: none.
Stops for the owner: none.
Proof: toy tests. No real use on record.

#### `flow`

```mermaid
flowchart LR
  a["Read the private flow file"]
  b["Probe proves the unattended mode"]
  c["Start the step's skill, detached"]
  d["Print RUNNING until it ends"]
  e["Print the NEXT line"]
  x{{"Refuse: no flow, or not unattended"}}
  a --> b
  b --> c
  c --> d
  d --> e
  a -.-> x
  b -.-> x
  classDef owner fill:#fde68a,stroke:#b45309,color:#1f2937
  class x owner
```

Status: built and proven: Read the private flow file; Probe proves the unattended mode; Start the step's skill, detached; Print RUNNING until it ends; Print the NEXT line; Refuse: no flow, or not unattended. Built only: none. Planned: none.
Stops for the owner: Refuse: no flow, or not unattended.
Proof: toy tests with a stand-in flow. The real skills have not run through it yet.

#### `record`

```mermaid
flowchart LR
  a["Refuse a reply the flow didn't produce"]
  b["Done or skipped: go on"]
  c{{"Pending: waits on the owner"}}
  d["Failed or silent: costs a try"]
  a --> b
  a --> c
  a --> d
  classDef owner fill:#fde68a,stroke:#b45309,color:#1f2937
  class c owner
```

Status: built and proven: Refuse a reply the flow didn't produce; Done or skipped: go on; Pending: waits on the owner; Failed or silent: costs a try. Built only: none. Planned: none.
Stops for the owner: Pending: waits on the owner.
Proof: toy tests with stand-in skills.

#### `step`

```mermaid
flowchart LR
  a["Load the goal"]
  b["Record the step in the run record"]
  a --> b
```

Status: built and proven: Load the goal; Record the step in the run record. Built only: none. Planned: none.
Stops for the owner: none.
Proof: the run records of real goals show their steps. No toy test calls it directly.

#### `pr`

```mermaid
flowchart LR
  a["Refuse until every step is done or skipped and each fixed issue has a defect test"]
  b["Move the version once if pr_bumps_version is on"]
  c["Push, retrying twice"]
  d["Open the pull request with each step's result"]
  o{{"Owner reviews and merges, or the release step merges with auto_merge on"}}
  a --> b
  b --> c
  c --> d
  d --> o
  classDef owner fill:#fde68a,stroke:#b45309,color:#1f2937
  class o owner
```

Status: built and proven: Refuse until every step is done or skipped and each fixed issue has a defect test; Move the version once if pr_bumps_version is on; Push, retrying twice; Open the pull request with each step's result; Owner reviews and merges, or the release step merges with auto_merge on. Built only: none. Planned: none.
Stops for the owner: Owner reviews and merges, or the release step merges with auto_merge on.
Proof: toy tests with a stand-in for GitHub, and real pull requests on this repo from before the flow.

#### `wait`

```mermaid
flowchart LR
  a["Record the question and exact words"]
  b{{"Owner answers with those words"}}
  a --> b
  classDef owner fill:#fde68a,stroke:#b45309,color:#1f2937
  class b owner
```

Status: built and proven: none. Built only: Record the question and exact words; Owner answers with those words. Planned: none.
Stops for the owner: Owner answers with those words.
Proof: no test calls it, and no real use is on record. Tests set a waiting goal by hand to prove that report shows it.

#### `answer`

```mermaid
flowchart LR
  a["Clear the question"]
  b["Goal runs again"]
  a --> b
```

`answer` moves only a waiting goal on (`ANSWER_STATUS` otherwise); a stopped goal comes back with `resume`.

Status: built and proven: none. Built only: Clear the question; Goal runs again. Planned: none.
Stops for the owner: none.
Proof: no test calls it, and no real use is on record.

#### `finding`

```mermaid
flowchart LR
  a["File the finding"]
  b["Stop the goal"]
  c{{"Owner reads the finding"}}
  a --> b
  b --> c
  classDef owner fill:#fde68a,stroke:#b45309,color:#1f2937
  class c owner
```

On a goal that is done or merged, `finding` only notes it (in the goal's `.extra.json`) and the goal keeps its status;
the board shows it on that goal.

Status: built and proven: none. Built only: File the finding; Stop the goal; Owner reads the finding. Planned: none.
Stops for the owner: Owner reads the finding.
Proof: no test calls this command, and no real use is on record. The same stop after 3 failed tries is proven under `go`.

#### `resume`

The operation session's repair for a failed or stopped goal worked in a session. It never starts a process; a worker
can't resume its own goal (`WORKER_SELF_REPAIR`). It refuses a goal that isn't failed or stopped (`RESUME_STATUS`), has no
session (`RESUME_NO_SESSION`: bind one, which revives it, or `watch.py resume` for a background worker), has lost its
worktree (`RESUME_NO_WORKTREE`), or whose done lines changed (`DONE_LINES_CHANGED`), and a session now serving another
goal (`SESSION_TAKEN`). Every check runs first, so a refusal writes nothing. Then it reserves the session under the pool
lock, resets status, tries, refusals, finding, waiting, note and report (as `sessions.py bind` does), logs who asked and
why, and sends the session "continue at <step> in <worktree>". If the send fails it says `(message not delivered)` and
prints the resend command.

```text
python3 scripts/goal.py resume board-held --why "usage limit passed"
RESUMED board-held at review
```

```mermaid
flowchart LR
  a["Check status, session, worktree, done lines"]
  b["Reserve the session"]
  c["Reset and log who and why"]
  d["Tell the session where to continue"]
  a --> b --> c --> d
```

Status: built and proven: Check status, session, worktree, done lines; Reserve the session; Reset and log who and why; Tell the session where to continue. Built only: none. Planned: none.
Stops for the owner: none.
Proof: toy tests (test-guards.sh).

#### `touches`

The operation session widens a goal's touches with a logged reason; a worker can't widen its own (`WORKER_SELF_REPAIR`).
PATH must be repo-relative and new (`TOUCHES_PATH`). Only `<runs>/<slug>.extra.json` changes, under a lock, so no writer
of the run record can erase it; the board shows the widened list, and the worker's next `record` (and `pr`, before its
lane) rewrites the goal file's `- Touches:` line.

```text
python3 scripts/goal.py touches board-held --add skills/workflow-health --why "the board reads health.py"
TOUCHES board-held +skills/workflow-health
```

Status: built and proven: Widen touches with a reason. Built only: none. Planned: none.
Stops for the owner: none.
Proof: toy tests (test-guards.sh).

#### Refusal codes

| Code | Means | Fix |
|---|---|---|
| `FORMAT_RULE <id>` | The reply breaks a format rule the step started under | Fix the reply as the message says, record again |
| `NO_STEP_LINE` | A session reply has no `STEP:` line | End it with the DEPTH line and a STEP line |
| `NOT_RUN_BY_FLOW` | The reply or run marker isn't where `flow` leaves them | Run `flow` for the step until it prints NEXT |
| `LANE_MISSING` | The qa lane hasn't passed on HEAD | `role.py lane SLUG qa` |
| `LANE_MISSING_UNCOVERED` | A goal ran with a cover and its uncovered rows have no passing local lane | `python3 skills/workflow-delivery/scripts/cover.py lane SLUG STEP` |
| `BODY_STALE` | The PR is open and its body still shows the old Regression lane text | `goal.py pr SLUG` reruns the pr step (re-sync, lane if needed, push), then retries the edit |
| `LATE_INPUTS` | After a late cover loss, the second bookkeeping commit changed a file a test may read | `goal.py pr SLUG` runs the whole lane on the new head |
| `COVER_MOVED` | The open PR's head moved or could not be read after the push, so the cover is dropped | `goal.py pr SLUG` reruns the pr step on the current head, with the whole lane |
| `COVER_NOBATCH` | merge.py was asked to batch a goal that ran with a cover | `merge.py SLUG` alone |
| `REVIEW_UNREAD` | A CHECK line names a review (plan-review, review) but the goal has no recorded read of it: `the <review> named in the CHECK line has no recorded read at this head (<sha7>)`, at merge as a refusal that fails the goal | Run the review again, end its reply with `READ: <40-hex head> full`, record it |
| `REVIEW_NOT_FULL` | A review's last recorded read says `partial`: `the <review> read <sha7> (not full)` | Run the review again over the full diff |
| `REVIEW_STALE` | A review's last read is older than a change to the branch's own files: `the <review> read <sha7>; the branch's own files differ at <head7>: <up to 3 paths and N more>`. A merge of main, a docs restamp, a run record, the tool's own VERSION bump or regen, and the tool's touches commit do not stale a read | Run the review again at the head |
| `READ_LINE` | A finished plan or review reply has a READ line that is not `READ: <40-hex> full` (or `partial`), whose sha is not a commit HEAD contains, or (for a goal started after reads_from) has none: no try is used | Add `READ: <40-hex of git rev-parse HEAD> full`, record again |
| `READ_COUNT_MISMATCH` | A reply's `READ: <40-hex> full` line has no `READ-COUNT: <n> of <m>` line after it, n is not m, m is not the line count of the pinned diff (`git diff --no-ext-diff --no-color --no-renames --no-textconv -U3 --submodule=short <merge-base>..<head>`, counted from bytes), or the head is not the branch HEAD and the line is not `for <short>`; no try is used. Only goals started with the check (`checks_from`) are asked. The numbers are the reader's own: a match proves the diff's size, not that it was read | Copy the pinned command, count its lines, write `READ-COUNT: <n> of <m>` right after the READ line, record again |
| `SEARCH_ADOPT_MISSING` | `goal.py new` for a goal whose Touches add a new tool file (under skills/*/scripts/, scripts/ or .github/workflows/, absent at the base ref) and no `--searched` text, or a value of none, x, n/a or tbd; nothing is frozen. A toy file is not a tool; with no base ref the check is skipped with a NOTE. It reads the field; it does not judge the search | `goal.py new ... --searched "<the online solutions searched and the one adopted, or why we build our own>"` |
| `WAITING_OWNER` | The goal waits for the owner | The operation answers |
| `NOT_WORKER` | A goal step outside a worker | Run it in the bound session as `LOOP_ROLE=worker ...` (the refusal prints it) |
| `WORKER_SELF_REPAIR` | A worker ran resume or touches | Ask the operation session |
| `RESUME_STATUS`, `RESUME_NO_SESSION`, `RESUME_NO_WORKTREE`, `SESSION_TAKEN`, `DONE_LINES_CHANGED` | resume can't run | As the message says |
| `ANSWER_STATUS` | answer on a goal that isn't waiting | resume a stopped goal instead |
| `TOUCHES_PATH` | touches PATH isn't repo-relative or is already there | Give a new repo-relative path |
| `TOUCHES_UNCOMMITTED` | `goal.py pr` found a recorded touch that the `- Touches:` line of `.loop/goals/<slug>.md` at the head does not carry (no line or no file counts). Every run with recorded touches is checked, after the touches commit and before each push `pr` makes (the branch, the wiki update, a stop's finding); no try is used (exit 2), and after ten refusals the goal waits. Not checked: other pushes of `loop/<slug>` (a hand push, a machine handover, a finding from `goal.py record` or `goal.py finding`, a hand-run `wiki.py prepare --commit`) and a path recorded after the last check | A path recorded while `pr` ran: run `goal.py pr SLUG` again. No line, a failed touches commit, or a stop on the last try: clear any hook error, put the printed line in the goal file, commit that file alone as `Goal: <slug> touches`, run `pr`. No goal file: restore it from the last commit that has it, then the same, and run the review again |

#### `show`

```mermaid
flowchart LR
  a["Print the run record"]
  a
```

Status: built and proven: Print the run record. Built only: none. Planned: none.
Stops for the owner: none.
Proof: toy tests.

## Delivery PRD rules (DEL-5..DEL-9)

### Depth by size (DEL-6)

`goal.py new` sizes the goal once, from its frozen done lines and touches: small is at most 3 done lines, no `github:`
touch and at most one code area (a path's first two parts, like `skills/workflow-release` or `src/api`; `docs/`,
`.loop/`, `dev/toy/`, `test/`, `tests/` and files at the repo root are no area). No touches counts as large. The step's
depth is then: the owner's override (`goal.py set SLUG --depth`), else `review_depth` full holds every goal to full, else
(`condensed`) a small goal runs condensed (one spec-review round, a lighter plan review, one review pass) and a larger one
full, with a condensed reply refused. Widening touches to a second area re-sizes a small goal large, never the reverse.
The pull request and the live board name the decided depth and why. The qa lane never changes with depth. A repo on
`condensed` sees its large goals held to full from this release on.

### Owner settings: `set`

`goal.py set` is operation-only (it refuses `LOOP_ROLE=worker`): nothing a worker runs lowers a goal's depth or raises its
budget. Values go to the operation sidecar `<runs>/<slug>.extra.json` under its lock, never to the run record. A depth set
after the plan or review is recorded refuses (`SET_AFTER_RECORD`): set it, then rerun with `flow.py SLUG STEP --again`.

```bash
python3 scripts/goal.py set my-goal --depth full --why "owner: touches the release path"
python3 scripts/goal.py set my-goal --bump minor --why "owner: adds a command"
python3 scripts/goal.py set my-goal --budget-minutes 180 --budget-tokens 5000000 --why "owner: big goal"
```

| Flag | Repo setting it overrides for one goal |
|---|---|
| `--budget-minutes` | `time_budget_minutes` (active step time only: time held in the pr queue, on a hold, on an owner answer or after a stop counts nothing) |
| `--budget-tokens` | `token_budget` |
| `--eta-extend` | adds N active minutes to the goal's ETA (needs `--owner-record`) |
| `--eta-choice` | `ship` records the steps left as skipped so the pull request goes on; `defer` retires the goal for the next release (needs `--owner-record`) |
| `--preflight` | the owner's answers to the goal's pre-flight list: `recommended` takes every recommendation, or `ID=ANSWER,...` one per item (needs `--owner-record`) |

Raising a budget (a larger number, or 0, which means none) needs `--owner-record ID` too; lowering one does not.

### Hard ETA (GRD-14, owner o52)

`new` records an ETA in the run record (`eta: {minutes, estimate, basis}`) and as an `- ETA:` line in the goal file: the live
board's estimate for a goal of that size (its high end) plus the margin (`eta_margin_percent`, default 25), rounded up to 5 minutes and at least 30, or the time
budget when the model has no estimate. It counts active step time, the clock the time budget uses. A goal that has spent its
ETA starts no new step (`flow.py` on a step's first call, `goal.py step`, `goal.py pr`): the call is refused with `ETA_PAST`
and the goal waits (`waiting.eta`, kind `owner`, so full auto never answers) with three choices under Needs you: `ship SLUG
now`, `extend SLUG by N minutes` or `defer SLUG`. The step it is on may finish. The operation session enacts the owner's choice:

```bash
python3 scripts/sessions.py owner-words "extend it by an hour" --ids my-goal      # prints OWNER-WORDS o61
python3 scripts/goal.py set my-goal --eta-extend 60 --owner-record o61 --why "owner: one hour more"
python3 scripts/goal.py set my-goal --eta-choice ship --owner-record o62 --why "owner: ship what is done"
python3 scripts/goal.py set my-goal --eta-choice defer --owner-record o63 --why "owner: next release"
```

The check-in's release header takes the latest of its started goals' hard ETAs (a goal with no ETA, or whose pre-flight is still open, counts by its
estimate) and says `hard ETA for N, estimate for M`; a release with no hard ETA reads as before. The margin is read when a goal is frozen.

### Pre-flight (#4535)

`new` also records `preflight: {items}` in the run record: each owner input the goal can foresee, with its options and a
recommendation. Always listed: `plan` (the plan step ends pending and waits unless `auto_approve` is on; the answer `approve ahead`
lets it take the recommended answers) and `budget` (the time budget; held and waiting time may count toward it). Listed only when a
dry run would refuse: `memory` (`min_free_memory_gb` above the free memory), `private` (the private-name list against the file names
the goal touches, the wiki pages every pr re-renders and the repo's name, redacted) and `quota` (GitHub API requests left under 50).
The check-in puts a goal's open items in one Needs-you line with the word `recommended`; the goal's ETA reads `ETA after your answers
(N open)`, never trips while an item is open, and counts from the last answer:

```bash
python3 scripts/goal.py set my-goal --preflight recommended --owner-record o64 --why "owner: take every recommendation"
python3 scripts/goal.py set my-goal --preflight "budget=keep" --owner-record o65 --why "owner: keep the budget"
```

Before the pr queue join, `goal.py pr` runs the `memory` and `private` dry runs again: a refusal the list did not have is logged on the
run as `missed_preflight` (with why it was not foreseen) and in its log, and printed as `MISSED PRE-FLIGHT`.

A goal frozen before ETAs existed gets one the same way: `--eta-extend N` with a record sets its ETA to N minutes.
The record must exist in `owner-words.tsv`, cover the goal's slug and never have been used before by any goal's extension,
choice or budget raise (`ETA_NO_RECORD`); nothing changes on a refusal. Extensions and the choice live in the sidecar; the
frozen ETA is never edited. Health warns on a live goal with no ETA, fails on an extension with no covering record and fails
on a goal a step past its ETA that is not waiting for the owner's choice (workflow-health: `eta-missing`, `eta-extended`,
`eta-overrun`).

### Release bump (DEL-5)

The release bump is patch: a removed file or a BREAKING commit is named in the reason, never a silent major (issue 170).
Minor or major only when the operation recorded it with `goal.py set SLUG --bump` (it does so right after freezing a goal
whose text or queue line says minor or major; `new` prints a WARN when the text names one). The release side is in
`skills/loop-files.md` (Release: commands and flows).

### Budgets (DEL-8)

A goal carries `budget: {minutes, tokens}` from the repo settings at freeze, 0 meaning none set. The token budget is a
spending limit: no new step starts at or over it (`BUDGET_TOKENS`). The time budget is advisory: the board flags it, and
nothing stops. Tokens add up across attempts of a step (failed tries and `--again` count). The live board prints one line
per running or held goal: `budget: 35m of 120m, 0.4M of 3.0M tokens`, `budget: 12m of 90m` (one half set), `budget: none
set`, with `, OVER time` or `, OVER tokens` appended when spent.

### What the minute budget charges (DEL-8, MON-4, #4534)

`time_budget_minutes` and the ETA count minutes a step or the pr lane is running. Never charged: a wait (`goal.py wait`, or a
session report that says waiting or paused), a hold, a wait in the pr queue, a lane lost to a moved base, and a session
that sent nothing for longer than the idle limit (`silent_minutes`, 30; `LOOP_SESSION_QUIET` seconds) with no step running:
after a finished step, a report or an answer it is charged at most that limit until its next entry. A step between
`start X` and its end is charged in full. A worker that builds quietly for longer sends `sessions.py report` as a heartbeat.
`goal.py show` prints `minutes`: `charged` (what the budget gate reads) and `wall` (first log entry to now).

### Resume (DEL-7)

A stopped or crashed goal goes on from its last recorded step, never from the start. A killed background step leaves its
`.job`; the next `flow.py` finds the dead pid and `record` counts one failed try. `goal.py show` adds `resume_at`: the first
of idea, plan, review, qa, ship not recorded, except `build` when idea and plan are recorded and no commit landed since
the plan (`review` once one did), and `pr` when all are. `goal.py resume` and mend's prompt name it, the exact next
command, HEAD and the uncommitted file count. `resume` resets the tries, so read them first. `flow.py SLUG STEP` on a
recorded step refuses with no try (`ALREADY_RECORDED`); `--again` reruns it on purpose, clearing that step and every
later one (result, depth, verdicts), never tries or tokens, and refuses while the step's job still runs.

### Nothing private ships (DEL-9)

Every push and GitHub write in delivery, release and monitoring runs `private.py` first: `goal.py pr` (the branch, the
title, the body), a finding's push (kept local on a hit: `FINDING_LOCAL`, shown under Issues), `wiki.py`, the release
steps and `merge.py`. The list is outside the repo, `$LOOP_PRIVATE_NAMES` or `~/.workflow-loop/private-names`, one regular
expression per line, case-insensitive, `#` lines are comments, and a line may start with `@public` or `@repos=a,b` to apply only to public repos or the named ones:

```text
# names that never ship
my-private-suite
owner@example\.com
```

A file of only comments says the scan is off on purpose. No file: the scan passes, the pull request says "nothing was
checked" and the board lists it under Issues. A broken file (unreadable, a bad pattern) refuses every push. A scan reads
the branch name, changed file names, every commit's added lines and message (a name added then removed still counts; a
commit that only removes one passes) and the named texts. A hit names its place and the list line, never the text:

```text
$ python3 scripts/private.py check
PRIVATE LIST: 2 patterns from ~/.workflow-loop/private-names
$ python3 scripts/goal.py pr my-goal
REFUSED (no try used): a private name would be pushed: notes.txt:1 (commit:1a2b3c4) matches list line 2; nothing was pushed. Fix: remove the text, then squash ... (PRIVATE_NAME)
```

<a id="private-name-hooks"></a>
### Private-name hooks (DEL-9, SET-8)

`python3 skills/workflow-setup/scripts/setup.py --git-hooks` (a default `setup` run does it too; `--no-git-hooks` or
`LOOP_NO_GIT_HOOKS=1` skips) writes `pre-commit`, `commit-msg` and `pre-push` into the git common dir's `hooks` folder.
Each runs `private.py hook staged | message "$1" | push` by absolute path with the same list. They are early feedback:
the push scan and the scans before every GitHub write stay the authority. Needs python3 3.8 or later. A repo with
`core.hooksPath`, or a hook of your own, gets the exact call line to add instead; a hook that already holds the call
counts as installed. `--check` prints the list and each hook (`installed`, `stale`, `foreign`, `missing`); health's `hooks`
rule warns on the last three and on a broken list.

The `pre-push` stub runs the scan first. Once it passes, a file or link named `pre-push.local` in the same hooks folder is run with the same arguments and the same ref lines on its stdin, and its output is shown; the push goes on only if it exits 0. With no `pre-push.local` the push behaves as before. A `pre-push.local` that is present but not executable, or a link whose target is missing, refuses the push with one line naming it and the fix (make it executable, or remove or rename it to switch it off). The stub sets `LOOP_HOOK_CHAIN_DIR` to its hooks folder while `pre-push.local` runs, and a stub that starts with that variable equal to its own hooks folder (a copy of the stub, or a link to it) refuses at once. `setup.py --git-hooks` prints a NOTE naming a `pre-push.local` when it writes the new stub beside one, and `--remove` never removes it and prints a NOTE. Older stubs, written before this chain, are left alone and do not run it.

<a id="private-name-hook-exit-codes"></a>

| Exit | Hook says | Means and what to do |
|---|---|---|
| 0 | nothing | clean, or a list of only comments (off on purpose; an empty file passes) |
| 1 | `REFUSED: a private name would be committed\|pushed: <place> matches list line <n>; nothing was committed\|pushed ... (PRIVATE_NAME)` | remove the text from that place and commit or push again; for a false positive edit that list line. A pre-push hit means a commit already holds it: amend or squash, then push |
| 2 | `REFUSED: the private-name list or scan is broken: ... (PRIVATE_LIST)` | no list file (o675: it stops, never reads clean), an unreadable one, a pattern is invalid or matches ordinary text such as an empty line, or git couldn't be read (a push over 500 commits: set `LOOP_HOOK_RANGE=<rev>` to scan from that rev). Nothing was committed or pushed; repair the line named |
| 1 | `pre-push.local`'s own output, then the push is refused | a `pre-push.local` beside the stub exited non-zero; nothing was pushed; fix what it checks, or remove or rename it to switch it off |
| 1 | `pre-push hook: pre-push.local is not executable. Fix: make it executable, or remove or rename it ...` | the file is there but has no execute bit; nothing was pushed; make it executable, or remove or rename it |
| 1 | `pre-push hook: pre-push.local is a link whose target is missing. Fix: remove or rename the link ...` | a broken link; nothing was pushed; remove or rename the link |
| 1 | `pre-push hook: pre-push.local runs this hook again (it is a copy of the stub or a link to it). Fix: remove or rename pre-push.local` | `pre-push.local` is a copy of the stub or a link to it, so it would loop; nothing was pushed; remove or rename it |
| 64 | `the hook is wired wrong` | the stub calls a mode `private.py` doesn't have; rerun `setup.py --git-hooks` |
| 142 | `the scan took too long and was killed` | a pattern is too slow (`LOOP_HOOK_DEADLINE` seconds, default 30); shorten the pattern |
| other | `private.py is gone`, `python3 is not on PATH` or `the scan failed unexpectedly` | the skills moved or python3 is gone: rerun `python3 .../setup.py --git-hooks`. To skip one commit or push git's own `--no-verify` is yours to decide; the push scan and the merge step still scan it |

"My commit was refused": the message names the place (`file:line (staged)`, `commit message`, `file name <private>...`,
`ref name ...`) and the list line, never the text; nothing was committed, so fix it and commit again. A file name that
matches is masked as `<private>`. `commit -a`, `--amend` and partial staging scan what git is about to commit; the lines
under `commit -v`'s scissors line and the comment lines are not scanned. A rebase, cherry-pick or `commit-tree` skips the
commit hooks; the push scan reads the commits a push would publish (up to 500, 4 MB of diff is the practical bound).
Annotated tag messages are not scanned. Windows has no alarm, so the time limit is not enforced there.

### Worker push guard

A mistake guard, not enforcement. The pre-push hook (the same one the private-name scan uses; a `pre-push.local` is run by that same hook, not by a second one) also
checks where it runs: inside a goal worktree (`<git common dir>/loop/worktrees/<slug>`), a push may update only
`refs/heads/loop/<slug>`. Main, other branches, tags and deletions are refused, and a push of several refs with one bad ref is
refused whole. The role is never read, only the location, so the operation checkout and the release step are untouched.
`private.py where` says `WORKER <slug>`, `NOT A WORKER (<why>)` or `UNKNOWN (<what>)`. The guard fails closed
(`WORKER_PUSH_INTERNAL`) when git's ref lines or `git rev-parse` can't be read.

Limits: `--no-verify`, `core.hooksPath`, a hook that was never installed and a push from the main checkout skip it. The real
backstop is GitHub branch protection on main (GRD-6) and a credential for workers scoped to `loop/*`.

### Issue 38 and 117 extras

A step reply's `VERDICT: <who>: <verdict>` lines are kept on the run record and listed under their step in the pull
request, with each step's tokens. Touches may name GitHub surfaces (`github:wiki`, `github:milestones`, `github:projects`,
`github:releases`, `github:labels`, `github:issues`); they make a goal large and are listed in the pull request. When a
goal deletes a file a tracked script or workflow names, the pull request carries `WARN: <script> names <path>, which this
goal deletes; it may write it back`. A worker session binds itself with `sessions.py bind SLUG self`.

### Refusal codes

| Code | Where | Fix |
|---|---|---|
| `PRIVATE_NAME` | `goal.py pr`, the git hooks | remove the text and squash, or edit that list line for a false positive |
| `WORKER_PUSH` | the pre-push hook, in a goal worktree | push only `loop/<slug>` (`goal.py pr` does); main, tags and other branches are for the operation session |
| `WORKER_PUSH_INTERNAL` | the pre-push hook | git's ref lines or `git rev-parse` couldn't be read (also a push from a bare clone); run `private.py where` in this folder to see why, then tell the owner |
| `PRIVATE_LIST` | every scan | repair the list; `private.py check` names the line |
| `FINDING_LOCAL` | a finding's push | the finding stays local; fix the hit, then push |
| `ALREADY_RECORDED` | `flow.py` | go on with the step it names, or `--again` |
| `SET_AFTER_RECORD` | `goal.py set` | set first, then `flow.py SLUG STEP --again` |
| `BUDGET_TOKENS` | `flow.py` | `goal.py set SLUG --budget-tokens N` from the operation |
| `BIND_SELF_UNSET` | `sessions.py bind SLUG self` | `sessions.py bind SLUG <ID>` |

### Checks by size (CBS-1, ASZ-1)

`scripts/sizing.py` sizes a goal from its plan (`Files:`, `Lines:`, `Gates:`, `Classes:`): small is 3 files or fewer, 150 lines or
fewer, no gate and no safety class; medium is 10 files or fewer and no safety class; large is everything else, and always large
under a safety class. The reason is stored with the size (`sized` in the goal's run record, separate from DEL-5's `size`). The
checks come from the table `checks_by_size` in the base branch's `.loop/config.json`, read from `origin/<base>` so a goal's own
branch can't lighten it; a row that drops or lightens a fixed check (build gate, full test run, two leak readers, every safety
class) is refused (`SIZING_BAD_TABLE`). A size row may list its test levels, `"levels": ["L0","L1"]` (plus "L2"): it is not a check, must hold L0 and L1, and any other list is refused (`SIZING_BAD_LEVELS`, naming the size and the level); without the key, small and medium run L0 and L1, large L0, L1 and L2. Sizing is off, and nothing here applies, until the base config carries the key. A size
only goes up: it is re-sized from the diff when review, qa and ship start and at `pr`, the checks the size adds are stored in
`sized.added`, and ship and `pr` refuse (`SIZING_ADDED_UNMET`) until each has a `CHECK:` line. A failed diff or config read
refuses with `SIZING_READ_FAILED`. The owner raises a size with `sizeline.py set SLUG SIZE --owner-record ID` (never down, never
under a safety class). At the cut, `cutcheck.py` lists the skipped or light checks; with `--require-full CHECK` it runs that
check's full `run` command (only a real test command: an empty `run` or a flow step prints `NO COMMAND` and fails, and a run that is still RUNNING is a FAIL), taken only from the base branch's table (`origin/<base>`, then `<base>`; never a goal branch or
the worktree), in each listed goal's worktree, and exits non-zero on a FAIL. `release.py` is not edited: run `cutcheck.py`, then cut.

## Moved from SKILL.md

Detail the skill's SKILL.md points to, kept word for word so no instruction is lost.

### Agent routing

`scripts/routing.py` (DEL-16) picks the agent per step. The private file `~/.workflow-loop/agents.json` (`$LOOP_AGENTS`) holds `profiles` (`heavy` = Claude from `agent_command`, `cheap` = Codex by default; each has `command`, `model`, `output` claude-json or codex-jsonl, `prompt` arg or stdin, an optional `login` probe, `cost_per_mtok`) and `routes` (`steps`: step to profile; `sizes`: small or large to profile; `gated`: steps a size route never moves, default review; `fallback`, default heavy). A step route beats a size route beats the fallback. Another agent is one more profile entry. With no file everything runs on heavy.

- `routing.py build SLUG` runs the build on its routed profile: Codex runs headless with the prompt on stdin (the goal, design and plan text inside it) and its changes are committed; a profile whose agent is missing or logged out prints one `AGENT_FALLBACK` line and leaves the build to the worker on Claude. A run that fails or changes no file prints `BUILD FAILED` with its fix, exit 1.
- `routing.py resolve STEP [--size small|large]`, `routing.py detect [--write]` (which agents are installed and logged in; `--write` puts the profiles in the private file, small goals to cheap when Codex is ready) and `routing.py show SLUG`.
- The run record gains `agents[step]` = profile, agent, model, tokens (input excluding cache reads, plus output), cost_usd, fallback and error; step tokens add into `tokens`, so `token_budget` counts every agent. Steps run in the worker session are noted as the heavy agent at `goal.py record`.
- On Windows the Codex shim is `codex.cmd`, found through `shutil.which`. Codex only edits files in the worktree under its own sandbox; delivery commits, and the worker pushes and runs gh. Where its sandbox can't write (the Windows sandbox is off, or `.git` is read-only), the build prints one `AGENT_FALLBACK` line, the record keeps the reason and the worker builds it on Claude; full access is never switched on without the owner's OK.

### Step tokens

`flow.py` records each step's tokens itself, from the agent's JSON output (input + output + cache-creation
tokens, no cache reads); report a step it didn't run with `goal.py step <slug> <name> --tokens N`.

### The regression lane

**The regression lane.** The loop runs only the affected rows, once per goal, in qa, within `test_budget_minutes`; the full suite runs on the schedule. Before your qa skill starts, `flow.py qa` runs the
lane, `python3 <workflow-regression>/scripts/regression.py run land --reuse`, in the background (`RUNNING` until it
ends). It runs through your flow file's `test_record` prefix when you set one (a receipt recorder, so your ship skill's
own check of recorded test runs can reuse it), and tests the committed HEAD only: an unclean tree fails it (`LANE_DIRTY`).
A failing or never-seen-failing row fails the qa step before your skill runs, and `goal.py record <slug> qa` refuses
until a qa lane passed on HEAD (`LANE_MISSING`; start one with `role.py lane <slug> qa`), except for a reply whose last
`STEP:` line is `failed` and that has no `PENDING:` line, which records as a failed try. `flow.py ship` and `goal.py pr`
run the same lane: on unchanged content it prints `REUSED` and runs nothing, and after a commit or a base merge it reruns
only the rows the change can affect. The release step itself (merge.py) doesn't rerun it; GitHub Actions still runs the
full suite.

### Pull request: version and push

With `pr_bumps_version` on, it moves the last number of the version file once on this branch first, unless the
branch already changed it. It retries a failed push twice, then prints git's full error.

### Switches that remove gates

Two keys in `.loop/config.json` remove gates, and each is off unless the owner turns it on:

- `"auto_approve": true`: `record` approves what a step leaves for the owner, logs it as auto-approved, and goes on.
- `"auto_merge": true`: after `pr`, the release step runs the `routines` from `.loop/config.json`, merges the pull request, bumps the version once and publishes a GitHub release with a CHANGELOG entry.

## The built-in flow

A step mapped to `built-in` in the flow file runs the routine below instead of a skill from your own suite, so the
package works with no suite at all. `flow.py` puts the step's section into the step's prompt. Setup fills an empty
suite with `built-in` for idea, plan, review, qa and ship; build, pr and release are run by delivery itself, as always.
Name your own skill for any step in the flow file, and it replaces that step's routine.

Every routine runs unattended: take the recommended answer at every question, approve nothing, merge nothing and push
nothing. A built-in step needs no probe: delivery's own build and pr steps already run under the same command and
prompt rules, and the command's allowed tools set the real limit.

## idea
Read `.loop/goals/<slug>.md`: its done lines are frozen. Read the code and pages the goal touches. Write
`.loop/goals/<slug>.design.md`: the problem in two or three sentences, two approaches with their cost and risk, the one
you chose and why, what each done line needs, and the open questions. Commit it.

## plan
Read the design. Check each claim against the code: name the files and functions to change and confirm they exist.
Write `.loop/goals/<slug>.plan.md`: the ordered build steps, the test for each done line (a regression row seen
failing before the change and passing after), what could break, and what is out of scope. Commit it. List anything only
the owner can decide as a PENDING line.
When sizing is on (the base branch's `.loop/config.json` has `checks_by_size`, CBS-1 and ASZ-1): write `Files:` (one path
per file, no directory or glob), `Lines:` (an estimate), `Gates:` and `Classes:` lines in the plan (`none` where there are
none). Once the plan file is written and before any review phase, run `python3 skills/workflow-delivery/scripts/sizing.py size <slug>`
and run each check in the form it prints; the stored forms set the DEPTH line, which it prints too. Before the STEP line write one line
per check it printed, `CHECK: <check> <form> <passes>` (for example `CHECK: red-team one-pass-no-rerun 1`), in its order;
a skipped check is still written with its form, and a reply stopped at its budget carries the same lines. The goal's size only
goes up: a check the size adds must have its CHECK line before ship.

## review
Read `git diff <base>...HEAD`. For each change, check it does what the plan says, handles errors and empty input,
keeps every script under 20 KB, adds no private value, name or machine path, and has a test. Fix what is clearly wrong
and commit; list the rest as findings, one line each, in your reply.
SCOPE-OPENER: For every diff the reviewer must ask these three questions; a yes to any one fails the review and names the line it breaks.
SCOPE-Q1: Does the diff do anything the done lines don't ask for?
SCOPE-Q2: Does it do anything the goal's "Not in this goal" list rules out?
SCOPE-Q3: Does it do anything a touched feature's Non-goal rules out?
Read the done lines from the goal file as first committed (git show of the commit that added it, never the working copy), the "Not in this goal" list from the plan file as first committed (the goal file has no such list), and each touched feature's Non-goal from the base (git show <base>:<its wiki page>, section "### Non-goals"; the plan or goal names the page). A diff that edits a done line, the plan's Not-in list or a Non-goals section is itself a finding naming that line. If no page is named, or the page or section is missing, write a finding line saying so; that finding alone does not fail the review.
SCOPE-PRECEDENCE: A scope break is never fixed, reverted or edited by the reviewer, whatever the first paragraph says about fixing; the reviewer's own commits must not add behaviour the done lines don't ask for. List the break as a finding and end the reply with `STEP: failed <why>`.
An idea that is not a break goes only in a line `IDEA: <text>` at column 0 (your own words, plain language, never copied from the diff, never about deleting, spending or changing tests); a break goes only in a finding, never in both. Ship's FILE lines are unchanged.
When sizing is on, first run `python3 skills/workflow-delivery/scripts/sizing.py rule <slug>`, run each check in the form it
prints and write its `CHECK: <check> <form> <passes>` lines before the STEP line, as the plan section says; a check the size
added since the plan needs its line before ship.

## qa
The regression lane has already run on this commit. Run the repo's check commands from `.loop/config.json` and try
each done line the way a person would, from the goal's Verify by hand steps. If a step needs a browser or a tool this
machine doesn't have, end with STEP: skipped and say what was missing.
When sizing is on, first run `python3 skills/workflow-delivery/scripts/sizing.py rule <slug>`, run each check in the form it
prints and write its `CHECK: <check> <form> <passes>` lines before the STEP line, as the plan section says; a check the size
added since the plan needs its line before ship.

## ship
Check the branch is ready for a pull request: the version and changelog follow the repo's habit, the docs that
describe the changed paths are updated, and the tree is clean. Commit what is missing. Don't push and don't open the
pull request: delivery does that. File what you found and did not fix, one line each, in your reply:
`FILE defect <Feature>: text` for a break of a Reviewed requirement outside this goal's touches, `FILE backlog <Feature>: text` for an
improvement, idea or saving (`Other` when no feature fits). A break inside the touches is fixed, not filed. Record files them once.
When sizing is on, first run `python3 skills/workflow-delivery/scripts/sizing.py rule <slug>`, run each check in the form it
prints and write its `CHECK: <check> <form> <passes>` lines before the STEP line, as the plan section says; a check the size
added since the plan needs its line before ship.

## sizing plan
Sizing is on for this repo (CBS-1, ASZ-1). Write `Files:` (one path per file, no directory or glob), `Lines:` (an estimate), `Gates:` and `Classes:` lines in the plan (`none` where there are none). Once the plan file is written and before any review phase, run `python3 {path} size {slug}`, then `python3 {path} rule {slug} plan` and run each check in the form it prints. The DEPTH line it prints replaces any depth wording above. Before the STEP line write one line per check it printed, `CHECK: <check> <form> <passes>` (for example `CHECK: red-team one-pass-no-rerun 1`), in its order; a skipped check is still written with its form, and a reply stopped at its budget carries the same lines.

## sizing check
Sizing is on for this repo. First run `python3 {path} rule {slug} {step}`, run each check in the form it prints and write its `CHECK: <check> <form> <passes>` lines before the STEP line; a check the size added since the plan needs its line before ship.

## sizing start
This goal's size row is {row} (provisional: `sizing.py size` sets the real row from the plan). The row lists these forms: {forms}. Run them in a condensed pass of this step and say so with DEPTH: condensed. Write the CHECK lines in the forms `sizing.py` prints, not these.

## sizing rounds
A plan gets the reviews its size's row lists, once. A read after a fix covers only what changed, and at most `{reads}` such reads run. After that, only a finding that makes the plan wrong is fixed, and the build's review checks that fix. A finding about wording alone is a build note at any round.

## sizing depth full
This goal's depth follows its size (its stored forms): run the skill's full pipeline, every phase, reviewer and pass it has, and say so with DEPTH: full. Never condense it on your own.

## sizing depth condensed
This goal's depth follows its size (its stored forms): run a condensed pass of this step, one spec-review round, a lighter plan review and one review pass, and say so with DEPTH: condensed.

## Exact command entries (as of main, 2026-11-13, when the Usage section was retired)

- Every skill holds the same `proctree.py` copy, which also holds the lane and goal helpers.

- `flow.py SLUG STEP` — Runs one step (idea, plan, review, qa, ship); a review or ship step stops at `step_budget_minutes` (default 30, never under 15), is recorded done with what it left and the goal goes on. In a worker session prints `IN SESSION` and the skill to run. Prints `RUNNING` until it ends. A step mapped to `built-in` takes its routine from `references/commands.md`, under The built-in flow. A step not yet started is refused past the goal's time or token budget (the same BUDGET_MINUTES and BUDGET_TOKENS lines as `goal.py step`); polling a running step or recording a finished one is never refused.

- `goal.py record SLUG STEP --in-session` — Records a finished step. Refuses a reply with no `DEPTH:` line, and a qa step with no passing lane on HEAD (`LANE_MISSING`). A `PENDING:` line that says none, nothing, n/a or nothing at all asks nothing and never makes the goal wait; a real item still waits for the owner, including one written on the line under a bare `PENDING:` heading. Goal steps (`step`, `record`, `pr`) refuse outside a worker session. A recorded ship reply's `FILE defect|backlog <Feature>: text` lines are filed once each as issues, a defect on no milestone and a backlog item on `Backlog: <Feature>` (`Backlog: Other` when no page matches), and printed as `FILED`, `SAME` or `NOTE`; an email address or the home folder in a line skips it. `--tokens N` adds the session's tokens for the step; `unknown` or nothing records nothing, so the goal reads tokens unread, never 0. A goal past `time_budget_minutes` (counted from its freeze) or `token_budget` starts no new step: `goal.py step`, `goal.py pr` and `flow.py` refuse with one line (BUDGET_MINUTES, BUDGET_TOKENS) until the operation raises it with `goal.py set --budget-minutes|--budget-tokens N --why ...`. `goal.py pr` merges the base and reruns the lane at most `max_merge_rounds` times (default 3); a further round is refused (MERGE_ROUNDS), the goal waits under Needs you, and `goal.py answer` starts the count again.
