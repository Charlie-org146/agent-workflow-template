# The console's rules page

The console is a second top-level session beside the operation session. It checks the operation against the owner's written rules and prints the check-in. It never builds, plans, merges or pushes. This page changes only on the owner's own typed words.

## Standing today

One line each, with the owner record it comes from. The rule check reads the paused goals and the task goals from the lists file ({lists}).

- (none yet: the owner adds a standing line by typing it; it is copied here word for word)

## Printed rules

Every check-in prints all of these, in this order, each with a tick, a cross or a question mark, and its number. `python3 skills/workflow-monitoring/scripts/console.py rules` measures the first six from this repo's own records and GitHub; it makes no model call and writes nothing.

| Rule | What it says | Its number |
|---|---|---|
| S1 | My task first: paused goals don't move. | the paused goals in the lists file |
| S2 | No ready goal waits: a goal ready for its next step has a worker. | {ready_wait} minutes |
| P1 | Nothing sits silent: a goal with no commit, step or report is named. | {silent} minutes (the silent_minutes setting) |
| P2 | A late step says why: a step past its usual time times the factor is named. | {late_factor} times the usual time |
| P3 | Green means merged: a pull request merges after its green run. | {merge_within} minutes |
| T1 | The weekly limit is shown, with how much it rose in the hour. | the console's own reading |
| T2 | No wake for nothing: a timer with nothing to report writes one line. | 0 |
| A1 | Five moments only: a task's start, the owner's steering, a question on their list, a task's end, a release cut. | the console's own count |

A broken rule is named in the check-in with the goal, since when and what was done about it.

## Places

- Records: {records}
- This rules page: {rules}
- Timer log: {log}
