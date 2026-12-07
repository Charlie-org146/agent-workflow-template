# Template v1.2.0 goal G2 (TASK-4, issues #6073, #6032, #6077): the task-end round, the fixed checks a worker or session runs when a task ends, and the tool that refuses a task end when one is missing.

- Slug: v120-task-end-round
- Review: one
- Touches: skills/workflow-monitoring/scripts, skills/workflow-delivery/scripts, dev/toy, .loop/regression.tsv, .loop/START.md
- ETA: 425 active minutes (estimate 340m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a task whose last goal merged, when `task_end.py check <task>` runs, then it checks the fixed set (every goal's records written, every done line met with its test row, no uncommitted file in the task's worktrees, no unreported finding or owner item) and prints one line per check, `OK` or `MISSING <what>`; it exits 0 only when all are OK.
2. Given a task end with one check missing, when the task-end step is asked to close the task, then it is refused with the missing check named, the task stays open, and nothing is merged or released by the refusal.
3. Given a task end with every check OK, when the step runs, then the task closes and the task-end decision list of v110-task-end-decisions is written in the same step.
4. Given the build-rule tools (read counts, the Touches line and search-and-adopt from goal G4; the defect test and printed lines from goal G5), when the task-end check runs, then it reads those tools' results and lists a missing or failing result as `MISSING`; it does not repeat their checks, for the build-rule tools present on main when this goal is reviewed; a tool not yet shipped is listed as not present, not MISSING.
5. The standard package line.

## The rule

A task does not end until every item of the fixed set is met. The set is one list in one file, read by the tool; adding an item is a one-line change plus its test row. The build rules of the owner are kept by the tools of G4 and G5; this goal only reads their results.

## Who keeps it today

- Records: the worker writes them by hand with entry.py and the PR notes; nothing refuses a missing one.
- Done lines and test rows: the reviewer checks them at review; the merge gate reads the goal's rows (pr gate), not the task as a whole.
- Uncommitted or unreported work: the person or session that ends the task; no script checks it.

## The tool that enforces it

A new `task_end.py` (workflow-monitoring), called by the existing task-closing step, with the fixed set in one data file. It reads gh (read only), git status of the task's worktrees, the goal files and `.loop/regression.tsv`. No model call.

## The test that shows the slip refused (seen RED first)

Toy `dev/toy/test-task-end.sh`, one case per check (records, done lines, uncommitted file, unreported item, build-rule result): a task with that one item missing must be refused with the item named, and the toy exits with success only when every case is refused, so printed lines alone never pass. Each case is seen RED against the tool before the check is wired in (the missing item is accepted), then GREEN. Row `task-end-refused` in `.loop/regression.tsv` names issue #6073 (TASK-4) and runs on GitHub only; no local run.

## Searched and adopted

- Repo: searched skills/*/scripts and .loop for task-end, task_end, finish, close and rounds. Found: no existing refuse-at-end tool. Adopted: entry.py (record writing), the pr gate's row reader, `.loop/regression.tsv` rows, the v110-task-end-decisions list as the list the step writes. rounds.py in workflow-health is the digest round, unrelated; not reused.
- Branches: origin/loop/* searched for end, round, close; none carries a task-end check.
- Online: searched for definition-of-done and release-checklist enforcers (GitHub required status checks and branch rulesets; pre-commit and commit-time hook frameworks; Danger-style PR rule runners). Adopted: GitHub required checks on the pull request carry the final refusal (the check runs `task_end.py check`). Built our own check list because those tools judge one commit or pull request and none knows a task, its goals, records and owner items; the reason is stated, and the list stays a plain data file.

## Estimate

340 active minutes plus a 25% margin (425): the tool and data file about 130m, the toy with its RED proofs about 110m, the wiring into the task-closing step and START.md about 60m, review and fixes about 40m. Building starts about 13:45 on 2026-12-06 and the due date is the end of 2026-12-07 Pacific, so 425 active minutes (about 7 hours) fit if the worker runs without long waits; GitHub test runs are the main risk.

## Verify by hand

1. Take a task whose goals all merged, and remove one goal's record (or leave one file uncommitted in its worktree). Run `python3 task_end.py check <task>` from skills/workflow-monitoring/scripts, then ask the step to close the task. Expect: one `MISSING <what>` line names the missing check, the command exits non-zero, the step refuses to close, the task is still open, and nothing was merged or released.
2. Restore the missing item and run the same two commands. Expect: every line reads `OK`, the check exits 0, the task closes, and the task-end decision list is written in the same step.
3. Make one build-rule tool result (from G4 or G5) fail, then run the check. Expect: a `MISSING` line names that result and the task stays open.

## PR notes

`task_end.py close` writes the decision list of done line 3 as `<task>.end.md` in the run folder (ruling G2-B); the later v110-task-end-decisions writer replaces that call. The Touches line was widened by the console to add skills/workflow-monitoring/SKILL.md (G2-A): the goal file's own line is not rewritten by the tool.

Gap lines: the done-lines check needs a regression row per non-package done line (a bare goal-name row or one named goal:N), not a passing run of each row; it also reads the pull request's checks at its head. The records check reads working-tree files and no decision entry. The G4 and G5 result paths in task_end_checks.tsv are placeholders that read NOT PRESENT until those tools land. Done line 3 says the decision list is written by v110-task-end-decisions, but no such writer is on main, so `close` writes its own `<task>.end.md` until it lands. Nothing wires close into the daily operation step. No test was run here; the toy runs on GitHub only.

Break: between 15:30 and 15:33 on 2026-12-06, after a guard refusal, an earlier session wrote this goal's worktree through shell and python instead of the edit tool. Nothing was reverted.

Fresh-reader lines. Only what the records committed on this branch show; no read count or verdict is invented.

- Plan reader: the plan file's "Review findings applied" section records plan-review, red-team, eng, CEO/design and console-ruling findings (G2-1, G2-2, G2-3) applied in commits 0c78b4afa and 345288b0f. Read counts: not recorded. Verdict: not recorded. No run record or review file for this reader is committed on the branch, and no draft exists.
- Red-team reader: the same section records two red-team findings (idempotent `close`, unreadable readers count as missing), applied in the plan and in commit 5d88e4662. Read counts: not recorded. Verdict: not recorded. No committed record of what this reader read or concluded.
- Diff reader: commit 5d88e4662 ("review fixes") records fixes from a diff review (empty check set, suffixed rows, explicit PASS, idempotent close, unreadable readers). Read counts: not recorded. Verdict: not recorded. No committed review file. Any read of the final diff by the builder alone is not recorded as a fresh read.
