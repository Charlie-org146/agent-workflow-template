# Costs: every check shows what it cost and what it found
Principle: 4 Cheap

Principle 4, Cheap · approved by you on 11-24 · 0 of 2 tools adopted, 0 in use today

*What it is:* A record every check writes, shown on the pull request and the board.

### Problem

- Every check costs me time and tokens whether or not it finds anything. Overnight, the red-team reruns mostly reworded the same breaks.
- Nobody can see which checks earn their cost, so none is ever retired.

### Where it runs

| Where | What happens there |
|---|---|
| In every check of a goal | The check records its time, tokens and findings when it ends. |
| On the goal's pull request | The step log lists them (GOAL-4). |
| On the board | Each check shows its cost per finding, and each goal, task and release its total. |
| At a release cut | The release shows the summary for each step, worst first (GOAL-5). |

### Functional requirements

- **COST-1** (Reviewed) Every check records its time, tokens and findings on each run. The board shows each check's cost per finding.
- **COST-2** (Changed) A check whose last `10` runs, for a kind of change, found nothing but process choices is flagged with its total cost. One line from me removes it or keeps it.
  - *What changed:* Your CHP-1.3, with the number moved to a setting.
- **COST-3** (Changed) Each plan records the minutes and tokens of every review it ran. The board shows them, and a review past `2` times its usual is flagged.
  - *What changed:* Your DEL-22.5. "Twice its usual" is now the limit factor, a setting.
- **COST-4** (Changed) The board shows what each goal, task, release and session has cost so far, against its budget.
  - *What changed:* Adds sessions (task 24, page sha e6ccff20).

### Non-functional requirements

- **COST-5** (New, Sensed) Every cost on the board says when it was measured and from how many runs, and a usual drawn from fewer than `20` runs is marked as early.

### Non-goals

- It never removes a check without my line.
- It doesn't set budgets (Budgets does).
- It doesn't choose a lighter form (Cheapest means does).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| COST-1 | Check runs with no recorded cost or findings. | 0 | The pull request lists tokens per step. Checks inside a step aren't costed. |
| COST-2 | Checks past the flag line with no flag. | 0 | Not measured yet. |
| COST-3 | Plans with no time and tokens recorded for each review. | 0 | The pull request shows tokens per step, not per review. |
| COST-4 | Goals, tasks, releases or sessions with no cost shown. | 0 | Not shown today. |
| COST-5 | Costs shown with no date or run count. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| COST-1 | After 10 goals, the board lists every check's minutes, tokens and findings, sorted by cost per finding. |
| COST-2 | After that many empty red-team passes on small goals, the board flags them with their minutes and the line that removes them. |
| COST-3 | After a plan finishes, the board shows each review's minutes and tokens. A review recorded at three times its usual shows a flag. |
| COST-4 | The board shows a task's spend against its limit. |
| COST-4 | The board shows each session's context and tokens per hour against its budget. |
| COST-5 | A usual drawn from fewer runs than the window shows as early. |
| COST-5 | A cost older than `1 day` shows as stale. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `usual_window` | 20 | "The usual" for a size is the middle value of this many recent finished goals of that size. |
| `limit_factor` | 2 | A time limit or a token budget is the usual times this. |
| `measure_max_age` | 1 day | A headline measure older than this shows as stale. |
| `empty_runs_flag` | 10 | A check with this many runs in a row that found nothing is flagged. |

### Reference

- adapted: [FinOps: unit economics](https://www.finops.org/framework/) Cost per finding is a unit cost.
- adapted: [Cost of quality](https://en.wikipedia.org/wiki/Quality_costs) What each check costs against what it prevents.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
