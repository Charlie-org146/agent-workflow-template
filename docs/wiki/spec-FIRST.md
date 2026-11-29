# Task first: the operation schedules my tasks ahead of fixes to its own tools
Principle: 8 Autonomous and human-friendly

Principle 8, Autonomous and human-friendly · approved by you on 11-24 · 0 of 2 tools adopted, 0 in use today

*What it is:* A rule in the operation session's scheduling.

### Problem

- On 11-23, after fast-cut merged, the operation put four tool fixes in a row ahead of my Task 1 goals: a fix for main's red tests, a local test-run fix, a PR-tool README fix and a slow-row fix. Each was right on its own. Together, they pushed every fast goal from the afternoon into the evening, and I had to say "the original fast goals first" (o899) to turn it around.
- The default should be the other way round: my tasks are the work, and fixes to the loop's own tools serve them.

### Where it runs

| Where | What happens there |
|---|---|
| In the operation session | Each time a worker or the heavy slot frees up, it picks the next goal by this rule. |
| On the board | The order shows, each goal marked task or fix, and I can reorder it. |

### Functional requirements

- **FIRST-1** (Changed) When the operation picks the next goal for a worker or the heavy slot, a goal from one of my tasks comes before a fix, patch or tool goal, unless Deliver first's stop list says otherwise. Ties go by the task's priority, then by the goal closest to merging.
  - *What changed:* Your TSK-1.1. "A task in my release brief" is now one of my tasks, and "DLF-1.3's safety list" is Deliver first's stop list.
- **FIRST-2** (Reviewed) A fix goal may go ahead of a task goal only when that task goal can't reach its merge without it, and there's no workaround the loop already has. The operation names the blocked goal and why no workaround fits. A fix that only makes things cleaner or faster waits.
- **FIRST-3** (Changed) When a tool bug hits a task goal, the operation uses a recorded workaround for that goal at once, opens one issue, and queues the real fix after the current task goals. The workaround never skips anything on Deliver first's stop list.
  - *What changed:* Your TSK-1.3. "DLF-1.3's list" is now Deliver first's stop list.
- **FIRST-4** (Reviewed) When main's own test run is red only on rows that pass on PR runs, task goals keep merging on their own green PR runs with no new reds. A red that reaches PR runs or a safety class still stops merges.
- **FIRST-5** (Reviewed) The board shows the schedule in order, each goal marked task or fix, with the reason any fix is ahead of a task. One line from me reorders it.

### Non-functional requirements

- None.

### Non-goals

- It never delays a fix to a safety class, a leak or a loosened test: those go first.
- It doesn't decide what's a task and what's a fix: a goal from one of my tasks is a task goal, and everything else is a fix.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| FIRST-1 | Minutes a ready task goal waits behind a fix goal that doesn't block it. | 0 | On 11-23 four tool fixes in a row went ahead of my Task 1 goals. |
| FIRST-2 | Fix goals scheduled ahead of a task goal without a named blocked goal and reason. | 0 | Not measured yet. |
| FIRST-3 | Task goals stopped by a tool bug that had a recorded workaround. | 0 | Not measured yet. |
| FIRST-4 | Task merges held by a red main whose red rows pass on PR runs. | 0 | Main is red on 3 tests today. |
| FIRST-5 | Fix goals ahead of task goals with no reason shown. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| FIRST-1 | With a ready task goal and a ready patch goal that doesn't block it, the slot goes to the task goal, and the record says why. |
| FIRST-2 | A PR-tool bug that has a known per-goal workaround is queued after the task goals, and the task goals use the workaround meanwhile. |
| FIRST-3 | The second goal to hit the same tool bug uses the first goal's workaround without asking, and the fix stays queued behind it. |
| FIRST-4 | Main is red on one row that passes on PR runs; a task goal with a green PR run and no new red merges. |
| FIRST-5 | The board shows a fix ahead of a task goal with its blocked-goal reason, and my reorder line moves it back. |
| FIRST-5 | I can also reorder by dragging on the board. |

### Settings

- This feature names no setting.

### Reference

- adapted: [Kanban Guide: classes of service](https://kanbanguides.org/english/) Expedite only true blockers. Standard work flows first.
- adapted: [Google SRE: error budgets](https://sre.google/sre-book/embracing-risk/) Reliability work goes ahead of feature work only past a set line.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
