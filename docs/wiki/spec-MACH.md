# Machines: any machine sets up the same way, and a restart loses nothing
Principle: 7 Reproducible, portable and adoptable

Principle 7, Reproducible, portable and adoptable · approved by you on 11-24 · 2 of 5 tools adopted, 2 in use today

*What it is:* A setup tool, and a guard that runs all the time in the operation session.

### Problem

- A crash or a new machine loses work.
- On 11-23 the Mac hung and rebooted with three planners and a build running at once.

### Where it runs

| Where | What happens there |
|---|---|
| At machine setup | A fresh clone, the checklist, a dry run and an apply. |
| After a restart | Timers, sessions and folder trust come back by themselves. |
| In the operation session, all the time | The memory lines are read from the machine log before any new work starts. |
| When a goal moves | A handover gives it to its new owning machine. |

### Functional requirements

- **MACH-1** (New) Any machine sets up the same way: a fresh clone, the checklist, a dry run and an apply reach a working operation session, on a Mac or on Windows.
- **MACH-2** (New) Each goal has one owning machine, shown as a label on its GitHub issue. A handover moves it safely, and no goal ever has two.
- **MACH-3** (New) A restart loses nothing. Committed and in-progress work survives, and each machine's timers, sessions and folder trust come back by themselves, so the only step left to me is reopening the app.
- **MACH-4** (New) A failed step retries `3` times, then stops with its reason. Backup and restore move state, never secrets. Cloud sessions add capacity for read-only and test work, and never push.

### Non-functional requirements

- **MACH-5** (New, Portable) A machine never runs out of memory because of the loop. A new worker starts only while the system's free-memory figure is at least 25%; a running lane stops when swap use passes 95% of its current size. (Planned, not yet built.) Below 20% free, or at 85% swap, idle sessions are archived and nothing new starts. (Planned, not yet built.) Below 10% free, or at 95% swap, the lowest-priority building goal is paused: its work is committed, not pushed, and it restarts when memory recovers.
- **MACH-6** (New, Fast) Every ready goal gets its own worker at once, unless a capacity limit holds it, and the board names the limit.

### Non-goals

- It doesn't state a goal's crash target (GOAL-10 does).
- It never moves secrets, keys or the private list between machines.
- It doesn't schedule goals (Operation does). It says when a machine can take one.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| MACH-1 | Machines whose setup needed a step outside the checklist. | 0 | Not measured yet. |
| MACH-2 | Goals with two owning machines. | 0 | Not measured yet. |
| MACH-3 | Restarts that needed more from me than reopening the app. | 0 | The reboot on 11-23 lost no commit and one test run. |
| MACH-4 | Steps that failed with no retry and no reason, plus pushes from a cloud session. | 0 | The retry setting is 3 on main. |
| MACH-5 | Times a machine crossed a memory line with no action on record, plus hangs and reboots under load. | 0 | On 11-23 the Mac hung and rebooted with three planners and a build running at once. |
| MACH-6 | Ready goals that waited for a worker while capacity was free. | 0 | Not measured yet. After the reboot on 11-23 the rule was one heavy job at a time. |

### Tests

| ID | Test |
|---|---|
| MACH-1 | A fresh Mac reaches a working operation session from the checklist alone. |
| MACH-2 | A goal handed to a second machine resumes there, and the first machine stops owning it. |
| MACH-3 | Quit the app mid-goal. After reopening it, the timers and sessions are back and the goal resumes. |
| MACH-4 | A step that fails retries up to the limit, then stops with its reason. |
| MACH-4 | A cloud session that tries to push is refused. |
| MACH-4 | A restored backup holds no key. |
| MACH-5 | A new worker starts only inside the start line. |
| MACH-5 | Past the archive line (`20% free, or swap at 85%`), idle sessions are archived and nothing new starts. |
| MACH-5 | Past the pause line (`10% free, or swap at 95%`), the lowest-priority building goal is paused with its work committed, not pushed. |
| MACH-5 | A reading is the lower of two taken a minute apart, so one swing doesn't trigger. |
| MACH-5 | A machine runs at most one live session for each `2 GB` of memory. |
| MACH-6 | A ready goal with capacity free gets a worker at once. |
| MACH-6 | A ready goal held by a limit shows that limit on the board. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `max_tries` | 3 | A failed step retries this many times, then stops. |
| `memory_start_line` | 25% free and swap under 80% | New work starts only inside this line. |
| `memory_archive_line` | 20% free, or swap at 85% | Past this line idle sessions are archived and nothing new starts. |
| `memory_pause_line` | 10% free, or swap at 95% | Past this line the lowest-priority goal is paused. |
| `session_memory` | 2 GB | One live session is allowed for each this much memory. |

### Reference

- adopted: [GitHub issues and labels](https://docs.github.com/en/issues) A goal's owning machine shows as a label on its issue. In use today.
- adopted: [Claude Code cloud sessions](https://code.claude.com/docs) Extra capacity for read-only and test work. In use today.
- adapted: [Temporal durable execution](https://temporal.io/in-use.md) Work that resumes where it stopped.
- adapted: [Kubernetes Lease](https://kubernetes.io/docs/concepts/architecture/leases/) One owning machine for each goal.
- adapted: [Dev Containers](https://containers.dev/implementors/spec) A machine set up the same way every time.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
