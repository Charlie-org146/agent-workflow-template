# Budgets: every step, goal, task and release has a token budget
Principle: 4 Cheap

Principle 4, Cheap · approved by you on 11-24 · 1 of 2 tools adopted, 1 in use today

*What it is:* A rule every step follows, read from the settings.

### Problem

- Every step spends tokens, and I only learn what a goal cost after it's done.
- A budget typed by hand is either too loose to mean anything or too tight to finish, so it ends up waiting for me.

### Where it runs

| Where | What happens there |
|---|---|
| In every step of a goal | Spend is counted as the step runs, from the agent's own usage report. |
| When a task starts a new goal | The task's spend is checked against its limit (TASK-5). |
| On the board | Each goal, task and release shows its spend against its budget. |

### Functional requirements

- **BDGT-1** (Changed) Every step, goal and session has a token budget: `2` times its measured usual, never above its ceiling in the settings. Spend past a budget is flagged with both figures.
  - *What changed:* Your DEL-28, with the rule for limits written out: the usual times one factor, under a ceiling. Adds sessions (task 24, page sha e6ccff20).
- **BDGT-2** (New) A task's limit is set in its brief, and a release's budget is the sum of its tasks' limits.
- **BDGT-3** (Changed) Tokens are read from the agent's own usage report, for every session a step starts and every governing session. Where no per-session report exists, the figure is an estimate and is marked as one.
  - *What changed:* Adds sessions (task 24, page sha e6ccff20).
- **BDGT-6** (New) A session past its context line (`500k` for a governor, `600k` for a worker) writes its snapshot and is compacted, with nothing lost (MACH-3).
- **BDGT-7** (New, Sensed) When the account's weekly use is on pace to run out before its reset, the board says so and names the three sessions that spent most, with how each figure was measured.
- **BDGT-4** (Changed) Waiting is done in a script, never by a model, so a wait spends no tokens.
  - *What changed:* The last part of your DEL-28, as its own statement.

### Non-functional requirements

- **BDGT-5** (Changed, Autonomous) No goal stops to ask me for more budget. Past its budget a goal is flagged and goes on, and only its task's spending limit stops new work.
  - *What changed:* Your DLF-1.2 said a budget raises itself up to twice the estimate and then asks me. With budgets computed from the usual, a goal past its budget is flagged and goes on, and the task's limit is the one stop.

### Non-goals

- It doesn't set the share of goals or tasks that must stay within budget (GOAL-7 and TASK-7 do).
- It doesn't stop a goal. Only a task's limit stops new work (TASK-5).
- It doesn't count money. Tokens are the unit.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| BDGT-1 | Steps, goals and sessions with no budget, plus overruns not flagged. | 0 | One budget covers every goal on main: 3,000,000 tokens. The plan step of #5880 alone used 639,212. |
| BDGT-2 | Tasks or releases with no budget. | 0 | No task has a limit. |
| BDGT-3 | Steps and sessions whose tokens were estimated and not marked as an estimate. | 0 | The loop already reads each session's usage. |
| BDGT-4 | Tokens spent while waiting. | 0 | Not measured yet. |
| BDGT-5 | Goals that stopped to ask me about a budget. | 0 | On 11-23 budget raises needed my typed words twice. |
| BDGT-6 | Sessions past their context line with no snapshot written. | 0 | Not measured yet. |
| BDGT-7 | Weekly runs past the pace with no board line naming the top three sessions. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| BDGT-1 | A toy step that spends past its budget is flagged with both figures. |
| BDGT-1 | A step with too few runs to have a usual uses its ceiling. |
| BDGT-1 | A session past `2` times its role's usual tokens per hour is flagged with both figures and goes on. |
| BDGT-2 | A release's budget on the board equals the sum of its tasks' limits. |
| BDGT-3 | A step's tokens on the pull request match its sessions' usage reports. |
| BDGT-3 | A session with an estimate and no report shows no figure and is marked as an estimate. |
| BDGT-4 | A wait for a pull request's checks spends no model tokens. |
| BDGT-5 | A toy goal at its budget keeps working, and its log shows the overrun. |
| BDGT-5 | A toy task at its limit starts no new goal and asks me one question. |
| BDGT-6 | A toy governor at `510k` of context shows `snapshot and compact` on the check-in and the board, and its snapshot file is written. |
| BDGT-7 | A toy weekly use ahead of its pace names the top three sessions with how each figure was measured, and none when it is not ahead. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `limit_factor` | 2 | A time limit or a token budget is the usual times this. |

### Reference

- adopted: [Claude Code and Codex usage reports](https://code.claude.com/docs) Tokens are read from the agent's own usage report. In use today.
- adapted: [Kubernetes ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/) A budget for each unit of work.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
