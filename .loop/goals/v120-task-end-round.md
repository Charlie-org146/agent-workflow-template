# Template v1.2.0 goal G2 (TASK-4, issues #6073, #6032, #6077): the task-end round, the fixed checks a worker or session runs when a task ends, and the tool that refuses a task end when one is missing.

- Slug: v120-task-end-round
- Review: one
- Touches: skills/workflow-monitoring/scripts, skills/workflow-delivery/scripts, dev/toy, .loop/regression.tsv, .loop/START.md
- ETA: 335 active minutes (estimate 267m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a task whose last goal merged, when `task_end.py check <task>` runs, then it checks the fixed set (every goal's records written, every done line met with its test row, no uncommitted file in the task's worktrees, no unreported finding or owner item) and prints one line per check, `OK` or `MISSING <what>`; it exits 0 only when all are OK.
2. Given a task end with one check missing, when the task-end step is asked to close the task, then it is refused with the missing check named, the task stays open, and nothing is merged or released by the refusal.
3. Given a task end with every check OK, when the step runs, then the task closes and the task-end decision list of v110-task-end-decisions is written in the same step.
4. Given the build-rule tools (read counts, the Touches line and search-and-adopt from goal G4; the defect test and printed lines from goal G5), when the task-end check runs, then it reads those tools' results and lists a missing or failing result as `MISSING`; it does not repeat their checks, for the build-rule tools present on main when this goal is reviewed; a tool not yet shipped is listed as not present, not MISSING.
5. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
