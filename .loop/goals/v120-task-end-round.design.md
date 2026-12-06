# Design: v120-task-end-round

## Problem

A task ends when its last goal merges, but no tool checks the task as a whole: a missing record, an unmet done line, an uncommitted file in a task worktree or an unreported finding can pass silently, because the pr gate reads one goal at a time and the task-end decision list of v110-task-end-decisions has no step that must succeed before it is written. The repo has task files (`.loop/tasks/<task>.md` with Goals and Lines), the run state per goal, `entry.py` records and `.loop/regression.tsv` rows; none refuses a task end.

## Approaches

1. A new `task_end.py` in skills/workflow-monitoring/scripts with a fixed set in one data file (`task_end_checks.tsv`: id, what it reads, the MISSING text). `check <task>` prints one `OK` or `MISSING <what>` line per check and exits 0 only when all are OK; `close <task>` runs the check, refuses on any MISSING, and on all OK writes the task-end decision list. Cost: one script, one data file, one toy. Risk: the set drifts from what goals really need; kept small and one line per item.
2. Extend the pr gate in skills/workflow-delivery to also read the whole task at the last goal's merge. Cost: touches the gate every goal passes through. Risk: a task-level slip blocks an unrelated goal merge, and the gate runs per goal, not at task end.

## Chosen

Approach 1. It leaves the per-goal gate alone, reads only (gh read only, git status of the task's worktrees, goal files, task file, `.loop/regression.tsv`) and makes no model call. The build-rule results (read counts, the Touches line, search-and-adopt from G4; the defect test and printed lines from G5) are read as results by one check; this goal does not repeat them. If a G4 or G5 tool is not yet on main, that check reads its result file and reports `MISSING` when absent.

## What each done line needs

1. `task_end.py check`: five check ids (records, done lines with test rows, uncommitted files, unreported finding or owner item, build-rule results), one output line each, exit code from the set.
2. `task_end.py close` refuses on any MISSING, names it, leaves the task file and the run state unchanged, merges and releases nothing.
3. `close` with all OK marks the task closed and calls the v110-task-end-decisions list writer in the same step (or writes the list file itself if that writer is not present).
4. A check that reads the result files of the G4 and G5 tools and lists a missing or failing one as MISSING.
5. The standard package line: toy `dev/toy/test-task-end.sh`, row in `.loop/regression.tsv` naming #6073, one case per check, seen RED then GREEN on GitHub only; START.md names the command.

## Open questions

- Where the G4 and G5 tools put their result files is not on main yet; the first build reads a path named in the data file and G4 and G5 set it. Not an owner decision.
