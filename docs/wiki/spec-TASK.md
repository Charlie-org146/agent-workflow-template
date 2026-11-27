# Tasks: work I name once, run as goals
Principle: 1 Guided

Principle 1, Guided · approved by you on 11-24 · 3 of 5 tools adopted

### Problem

- I think in pieces of work ("make checks fast"), not single changes. I need one place to say a piece of work once and see it through.
- A piece of work can run for days with nothing telling me what it has cost, or whether it's getting anywhere.

### Where it runs

| Where | What happens there |
|---|---|
| On GitHub | A task is an issue in its release's milestone, with its goals as sub-issues. |
| In the operation session | The loop splits the task into goals and starts them. |
| On the board | Each task shows with its goals, its state, its ETA and its spend. |

### Functional requirements

- **TASK-1** (Changed) A task is one GitHub issue that holds its brief: its name, what it's for in my words, the requirements it delivers or the issues it fixes, and its spending limit. Its milestone is its release, if it has one. It starts when I open it or add the approved label, and only I edit its brief.
  - *What changed:* Was a brief file with done-when lines. Now a GitHub issue that points at requirements or issues, with a spending limit, and its milestone is its release. It starts on my approval, and GitHub's edit history keeps each change to the brief.
- **TASK-2** (Changed) I can add a task at any time by opening a GitHub issue. It shows on the board, a GitHub Project, with its name, state (queued, running, waiting, done or replaced), the goals it produced and its ETA. A task doesn't need a release to exist.
  - *What changed:* Adds "by opening a GitHub issue", and "one task list" becomes the board, a GitHub Project. The rest is your Reviewed text.
- **TASK-3** (Reviewed) Tasks are independent of each other. A task that needs another one finished names it, and doesn't start before that one is done. Two tasks that touch the same files can both build; the second merges up before its tests.
- **TASK-4** (Changed) A task runs as one or more goals, and the loop splits it into goals without asking me. Each goal is a sub-issue of the task's issue. The issue is closed as done only when the requirements it delivers meet their targets on main, or the issues it fixes are closed, and all its goals have merged.
  - *What changed:* Done is measured by outcome, not by done-when lines. The loop makes the split into goals, and each goal is a sub-issue of the task's GitHub issue.
- **TASK-5** (New) Each task has a spending limit, in hours and tokens, set in its brief. At `80%` of the limit, the board warns me. At the limit, the task starts no new goal and asks me one question: continue with a new limit, cut scope, or drop it.

### Non-functional requirements

- **TASK-6** (New, Sensed) A task's ETA is a commitment: at least `9 in 10` tasks are done by their first ETA, and a passed ETA shows as missed, with its cause and a new one.
- **TASK-7** (New, Cheap) At least `9 in 10` tasks finish within their first spending limit.

### Non-goals

- It doesn't pick which tasks ship together (Releases does).
- It doesn't run a change itself (Goals does).
- It doesn't order my tasks against fixes (Task first, under Autonomous, does).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| TASK-1 | Tasks running without my approval, plus briefs edited by anyone but me. | 0 | Not measured yet. Tasks are 12 brief files in the repo, and the Fast task's brief names six features and no limit. |
| TASK-2 | Tasks I added that the board doesn't show. | 0 | Not measured yet |
| TASK-3 | Tasks started before a task they name was done. | 0 | Not measured yet |
| TASK-4 | Task issues closed as done with a target unmet, an issue open or a goal unmerged. | 0 | Not measured yet. The Fast task is done "when every goal is merged", whatever the speed. |
| TASK-5 | Tasks that spent past their limit without asking me. | 0 | No task has a limit. The Fast task has run since 11-21. |
| TASK-6 | Share of tasks done by their first ETA. | At least `9 in 10` | Not measured for tasks yet. On 11-23 every goal on the critical path missed its ETA at least once. |
| TASK-7 | Share of tasks done within their first spending limit. | At least `9 in 10` | Not measured yet: no task has a limit. |

### Tests

| ID | Test |
|---|---|
| TASK-1 | A task issue that I neither opened nor labelled approved doesn't start. |
| TASK-1 | A brief edited by anyone but me stops the task until I approve it again. |
| TASK-1 | A task that points at an Unreviewed requirement can't start. |
| TASK-2 | Open an issue as a task. It shows on the board as queued, by name. |
| TASK-2 | A task's goals show under it on the board, each with its state. |
| TASK-3 | A task naming another can't start until that one is done. Two tasks with no dependency can both be running at once. |
| TASK-4 | A task whose last goal is still open can't be closed as done. |
| TASK-4 | A task whose requirement misses its target on main can't be closed as done. |
| TASK-4 | Merging one of a task's goals closes that goal's sub-issue and leaves the task's issue open. |
| TASK-5 | A toy task at its limit starts no new goal and asks one question with the three choices. |
| TASK-5 | A toy task at `80%` of its limit shows a warning on the board. |
| TASK-6 | A toy task past its ETA shows as missed, with its cause and a new ETA. |
| TASK-7 | The board shows each task's spend against its limit. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `warn_share` | 80% | A spending limit warns me when spend reaches this share of it. |

### Reference

- adopted: [GitHub issues and sub-issues](https://docs.github.com/en/issues) A task is one issue, and its goals are its sub-issues.
- adopted: [GitHub milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones) A task's milestone is its release.
- adopted: [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects) The board that lists every task.
- adapted: [Shape Up: the pitch](https://basecamp.com/shapeup) A short written brief, set before work starts.
- adapted: [Shape Up: appetite and the circuit breaker](https://basecamp.com/shapeup) A fixed amount to spend, and a stop when it's used up.

### Revisions

- Draft 6, 2026-11-24: every feature says where it runs.
- Draft 5, 2026-11-24: main as staging, and a production branch that only a release changes.
- Draft 4, 2026-11-24: your five adoptions written in.
- Draft 3, 2026-11-23: your two rules applied, numbers as settings and tools named.
- Draft 2, 2026-11-23: written by operation-top from your review.

---
