# Only what was asked

- Slug: v110-fit-task-approval-2
- Review: one
- Touches: skills/workflow-delivery/scripts/task_issue.py, skills/workflow-delivery/scripts/task_lists.py, skills/workflow-delivery/scripts/task_record.py, skills/workflow-delivery/scripts/task_start.py, skills/workflow-delivery/scripts/goal.py, skills/workflow-delivery/SKILL.md, skills/workflow-delivery/references/commands.md, dev/toy/test-task-issue.py, .loop/regression.tsv, .loop/START.md, .loop/regression-relevel.tsv
- ETA: 395 active minutes (estimate 315m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. One tool command opens a task issue from a brief file, byte for byte (title, body, milestone), only on an owner-typed ledger row naming the task and the brief's sha256. A console record or a row without both opens nothing. A toy is seen red, then green.
2. Its first use opens tasks 1 to 3 from the briefs file (sha256 3c5403cdc63562892a9769903d9abc8666f6a6ad09c883b0b1bed0e1f7b151c8) in milestone v1.1.0, after the owner's typed row.
3. A goal whose task issue the owner approved, and whose two lists sit within that brief's "In this task" and "Not in this task", starts with no question to the owner. A safety class still asks (DLVR-2). A toy shows both cases.
4. A goal whose lists go beyond its task's brief can't freeze. A toy shows it red, then green.
5. The docs and test checks pass, and existing tests and rows stay as they are.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
