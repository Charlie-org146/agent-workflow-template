# plan r3 (public copy) and the task 28-30 files are in the repo (owner C974, C1027, o1266; console C981, C998)

- Slug: v110-r3-files-3
- Review: one
- Touches: .loop/plan.md, .loop/tasks, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv
- ETA: 325 active minutes (estimate 259m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. .loop/plan.md holds plan r3's approved public text (sha256 6167e6c12139…, owner C1027) byte for byte, replacing #6020's r2 copy.
2. .loop/tasks/task-28.md, task-29.md and task-30.md each hold Release v1.1.0, their Goals, `- Page: tasks-28-30 | 9c3d47afe2b15a43b1a148c90de8bccbf91f8e0fe2c87ced1167379abfda3ce0 | o1266` and one `- Lines <goal>: [...]` per goal exactly as the page; task_record parses them and a toy shows covers() on one goal.
3. No other file changes.
4. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- Why every task file carries all 12 `Lines` entries: tasks 28, 29 and 30 share one approved page (sha256 9c3d47afe2b1…), and `task_record` checks every goal heading of that page against the Lines of the one task file it reads. A file with only its own goals' Lines is refused for every goal. Each file's `- Goals:` line still lists only its own goals (6, 3 and 3), and a goal's task is found from that line alone, so no goal opens under another task. The toy shows this on fixtures.
- v1.2.0 carry: change `task_record` to check only the task's own goals, so a shared page needs no extra Lines. Not done here (done line 3: no other file changes).
- Plan r3's public text is copied byte for byte (sha256 6167e6c12139…); the page is named by sha only. No path to either draft is in any committed file.
- Proof: `python3 dev/toy/test-r3-task-files.py` gives 54 PASS and exits 0 here; on a tree without the files it fails (10 FAIL, exit 1). The qa lane passed 11/11 local rows.
- `.loop/regression-runs.tsv` also changes in the PR: it is the delivery tool's own run record, written by every `goal.py pr` ("pr: record issue states and the lane's results" commits), not a change of this goal. The regression row `r3-task-files` has a one-scenario description set through `regression.py add --desc`.
