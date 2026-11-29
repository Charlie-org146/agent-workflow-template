# Task 19, the task-level start review (owner o1142, TD2518): a task's approval record opens the starts of its goals, and one question asks only for what the task's page didn't list (owner o1136, o1137; page sha256 745dc65040...).

- Slug: v110-task-start
- Review: one
- Touches: skills/workflow-delivery, skills/workflow-monitoring, .loop/tasks, dev/toy, .loop/regression.tsv, skills/workflow-setup/scripts/settings.py
- ETA: 970 active minutes (estimate 773m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a task file that carries my approval record, the page's sha256, each goal's done lines and the listed safety items, when a goal of that task is frozen and its turn comes, then it starts with no line from me, and its `start_answer` names the task's record.
2. Given a goal whose frozen done lines differ from the page's lines for it, then one question names the difference and the goal doesn't build until it is answered.
3. Given start items, some on the page and some not, then only the missing items are asked, numbered under their own code, and the listed ones need no answer.
4. Given a safety class found after the start that the page didn't list, then one question is sent for that item, once; that part is held and pr and merge refuse while it is open; the task's other goals go on.
5. Given a goal with no task file, or with deliver-first off for its task, then it still needs `approve start <slug> <code>`, as today.
6. Given a task file whose sha256 doesn't match the one in my record, or a record that isn't in the ledger, then no start opens on it.
7. Given a console record offered to open a start, then it is refused (CNSL-7 as changed).
8. Task files for tasks 2, 18 and 19 carry their records (o1095, o1124, and task 2's), with the `one_review` setting text as drafted.
9. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- Task 2's record is o1081, the owner's approval of task 2's six done lines (no page-file sha exists), so task-2.md has no Page line and opens no start.
- task-2.md and the new Record line in task-18.md (o1095, with o1154 as the later re-approval of the same page) were written by hand: no tool writes .loop/tasks files. task-19.md already carries o1124 and is unchanged.
- settings.py is 20,477 bytes, a 2-byte margin under the file size cap.
- docs/wiki/Deliver-first.md is main's pointer page; the branch's one added row in its generated test table (task-start-record) is dropped from that page.
- Evidence outside the gate: a hand run of the goal's own row at 3ca228e45 printed PASS task-start-record, RESULT 1 passed (0 reused), 0 known, 0 failed, 0 unproven. The goal's rows are to be proven on the PR's GitHub run (L1); the PR merges only on a green GitHub run of its exact head with those rows passing.
- QA was recorded as failed at 3ca228e45 (done lines 4 and 7). The fix waits until after the Nov 30 reset (TD2975).
- Ruling, done line 7 (TD2975): a "console record" is a ledger row that (i) has a writer field naming the console session ("console" or "owner-console"), or (ii) has an id of the console's form (C plus digits), or (iii) cites a C-number among its ids as its source. Any of the three is refused for opening a start; relays --from top stay refused as now. The toy gets one case per form.
- Ruling, done line 4 (TD2975): the key is the goal plus the item (its class and action), not the set of classes. A new unlisted item gets its own one question, once, and never re-sends an earlier one.
