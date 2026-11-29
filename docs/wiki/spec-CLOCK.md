# Time limits: every step has a limit, and a late one says why
Principle: 3 Fast

Principle 3, Fast · approved by you on 11-24 · 0 of 2 tools adopted, 0 in use today

*What it is:* A rule every step follows, read from the settings.

### Problem

- When a goal is late, I can't tell which step made it late.
- A step with no limit can wait all night: on 11-22 to 11-23 no goal merged for about 14 hours.

### Where it runs

| Where | What happens there |
|---|---|
| In every step of a goal | The step's limit starts when the step starts. |
| In GitHub Actions | A job carries its limit as its timeout. |
| On the board | Lead time shows for each step and each goal, and a late step shows its cause. |

### Functional requirements

- **CLOCK-1** (Changed) Every step on GOAL-2's list has a time limit in settings, with template defaults, and a repo may change them. The checks themselves (health, the docs check, the board) also have limits.
  - *What changed:* Your DEL-17.1. "DEL-19's list" is now GOAL-2's list.
- **CLOCK-2** (Reviewed) Lead time is measured per step and per goal, from my ask to main, and shown on the board.
- **CLOCK-3** (Reviewed) A step over its limit shows as missed with its cause, and the next step starts at once; no step waits silently.
- **CLOCK-4** (Reviewed) Each check has a time limit at each level: a goal step, a PR, a merge and a release. A check over its limit shows "missed: <cause>", and the next step starts at once.

### Non-functional requirements

- **CLOCK-5** (New, Fast) A step's limit is `2` times the usual time of that step for goals of that size, and never above its ceiling in the settings.

### Non-goals

- It doesn't set a goal's overall lead-time target (GOAL-6 does).
- It doesn't say what an ETA is, or count missed ones (TASK-6 and RLS-7 do).
- It doesn't make a step faster. It shows which one was slow.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| CLOCK-1 | Steps with no limit in settings. | 0 | The settings hold three limits: 30 minutes a step, 15 for tests and 25 for preparing. |
| CLOCK-2 | Merged goals with no per-step lead time. | 0 | Not measured yet. |
| CLOCK-3 | Steps over their limit not shown missed. | 0 | fast-cut waited about 14 hours for answers on 11-23. |
| CLOCK-4 | Checks over their limit with no cause shown. | 0 | Not measured yet. |
| CLOCK-5 | Share of steps that finish within their limit. | At least `9 in 10` | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| CLOCK-1 | Change a step's limit in settings: the new limit applies with no code change. |
| CLOCK-1 | A step with no limit of its own uses `30 minutes`. |
| CLOCK-2 | After a toy goal merges, the board shows its minutes for each step. |
| CLOCK-3 | A step past its limit shows "missed (was …): cause". |
| CLOCK-4 | A check past its limit shows its cause, and the goal's next step has already started. |
| CLOCK-4 | A job in GitHub Actions carries its limit as its timeout. |
| CLOCK-5 | With fewer than `20` runs of a step, its ceiling is its limit. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `usual_window` | 20 | "The usual" for a size is the middle value of this many recent finished goals of that size. |
| `limit_factor` | 2 | A time limit or a token budget is the usual times this. |
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `step_limit` | 30 minutes | The time ceiling for a step with no line of its own. |

### Reference

- adapted: [DORA four keys: lead time for changes](https://dora.dev/guides/dora-metrics-four-keys/) Lead time per step and per goal.
- adapted: [Google SRE: service level objectives](https://sre.google/sre-book/service-level-objectives/) A limit with a share that must meet it.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
