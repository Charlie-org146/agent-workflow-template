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

1. The owner types ONE row naming the tasks (done line 2): `sessions.py owner-words "<the owner's words>" --ids task-1,task-2,task-3,sha256:<16 or more hex digits of the briefs file, 3c5403cd...>` as the owner's own words (`--from owner`).
   Expect: the ledger holds that one row, written as `operation`, `operation-mac` or `operation-pc`, and `sha256sum` of the briefs file starts with the same digits (3c5403cdc63562892a9769903d9abc8666f6a6ad09c883b0b1bed0e1f7b151c8).
2. From a checkout of the public repo, run `python3 skills/workflow-delivery/scripts/task_issue.py open FILE --task N --title "TITLE" --owner-record ID` once for each of the template tasks 1, 2 and 3 (the heading text of each `### N.` line is the title).
   Expect: the first stdout line is `https://github.com/<owner>/<repo>/issues/<number>`; each issue has the heading's title, the section's text as its body and milestone v1.1.0; stderr prints `REPO <owner>/<repo>` first. The issue bodies carry the owner's quoted words and C-numbers: the owner's row approves that exposure.
3. Run the same command for task 5 (the other repo's section) and again for task 1.
   Expect: task 5 is refused naming "Template" and opens nothing; task 1 a second time is refused ("already exists") and opens nothing.

## PR notes

What this changes: `task_issue.py open` opens a task issue from the approved briefs file (sha256 3c5403cd...) only on one owner row naming the task and the sha; `goal.py new --in/--not-in` writes a goal's two lists and refuses a goal whose lists go beyond its task's brief (`task_lists.py`); `task_record.covers` gains a Brief route that is OFF. The commit history carries the console's per-diff approvals (build d395f25a..., fix a9332e7c..., row diffs 231ca2e3... and 24562d93...). C1505 re-froze this goal as `v110-fit-task-approval-2` with the briefs file at sha 3c5403cd (the earlier 910836ef copy is never opened on the public repo).

The switch: the question-free start is OFF. It is the one line `BRIEF_STARTS = False` in `skills/workflow-delivery/scripts/task_record.py`, decided in ONE place, `task_record.brief_starts_on(top)`, from the committed text of `refs/remotes/origin/main` (full ref, `--no-replace-objects`, every `GIT_*` variable scrubbed, strict UTF-8, `ast`: exactly one module-level binding to True); any failure is OFF. No config is read and none is written. It stays off until a later owner-started goal merges the line as True; that goal's start is a security class, and its frozen done lines must name the binding goal and the tamper-evident owner-row check as landed first (nothing in code enforces that order). Done line 3 therefore ships dormant: merging changes nothing about who starts untyped, and a toy proves the route with a temp `origin/main` holding True.

Known gaps (recorded, not fixed here): (a) the task file's `Goals:` line binds a goal to a task and its `Brief:` line's N picks the brief; the file is unreviewed, and one owner row covers every goal that names it (a retarget of N from task 1 to task 2 is covered by the same row); (b) the Brief route binds the brief's two lists as text only, not the goal's done lines, files or declared classes; (c) the writer column is the only owner-typed test: a process that can set the operation session could write such a row (`v110-fit-task-approval-2-other-1`); (d) done line 4: a goal frozen first and listed on a task AFTER its freeze, with lists beyond the brief, freezes and is stopped only at start (C1513; `-other-2` closes the family); (e) a goal that flips `BRIEF_STARTS`, edits the code that decides it or rebinds it at run time is not caught by the scan; the scope reviewer and the PR review are the check, and the flip takes effect only once merged; (f) the local `origin/main` ref can be moved by a local process, covered at the gates by fetch plus `ls-remote`; (g) a start run from a goal's own worktree uses that worktree's code (the operation runs the start from the main checkout's scripts, C1521). Also: a closed, edited or never-opened issue changes nothing at start; the duplicate-title check is sequential only and fails closed at 1000 issues; the first use publishes the owner's quoted words and C-numbers on the public repo (the owner's row approves that).

Residuals (non-blocking review notes) are filed as `v110-fit-task-approval-2-other-3` (plan rounds) and `v110-fit-task-approval-2-other-5` (code review).

Reviews on disk (.git/loop/runs/): plan rounds r1 to r12 (`v110-fit-task-approval-2.plan-r<N>-*.txt`), the code review and its delta (`...review-1/2/delta.txt`), the leak readers (`...leak-1/2.txt`), the qa lane log. QA: lane qa on the head, RESULT 9 passed, 2 known, 0 failed; toy tables green; 7 rows seen red. No spec page text and no How-to page changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
