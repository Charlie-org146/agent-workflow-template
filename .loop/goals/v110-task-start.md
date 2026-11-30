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
- Done line 7 probe, lowercase id c12: covered, not refused. The ruling (TD2975) says C plus digits; the toy has one case per form and the lowercase form is noted, not changed.
- Docs, pre-existing on main and outside this goal: routines.tsv lines 2 and 3 (FORMAT Runbook, DOC-16); the 17 spec-page LINKS lines (DOC-19: spec-BDGT, CNFG, DCID, FIRST, GOAL, HLTH, MACH, OPER, QUICK, RED, RLS, TEST); the 4 promote-* SCENARIO rows (promote-red, promote-skips, promote-not-main, promote-sha-mismatch). The 10 pointer pages hold only "moved to SPEC-ID" lines, so `restamp-own` skips them (deliver-first line v110-console-package-other-5); they stay STALE.
- Docs, this goal: How-to-use-Monitoring, -Operation and -Check-in-and-board were edited truthfully (0e26a8825, d9fab888e).
- reviews.tsv: the stray `--help` line (01:50:10Z, a mistaken `restamp-own --help` that stamped 8 How-to-use pages with no review) is void. It stays; nothing was deleted and no restamp was run (TD3027, option 3).
- Fresh reader (a subagent, no web, no network) on those 8 How-to-use pages at 0e26a8825: Operation pass; Autonomous-sizing, Cheap-checks, Check-in-and-board, Checks-by-size, Deliver-first, Monitoring and Task-first fail. Findings: "written, not built" on Autonomous-sizing, Checks-by-size, Deliver-first and Task-first (the code exists); old IDs on Cheap-checks, Deliver-first and Task-first; Monitoring cites a references/commands.md that does not exist. Two of the findings were this goal's and are fixed in d9fab888e (Check-in-and-board's "eleven briefs" is now 19; Monitoring's "progress function" now names `tell`). The rest is main's wording, outside this goal.
- Docs STALE lines left at the head (TD3033): the 10 pointer pages Autonomous-sizing, Cheap-checks, Check-in-and-board, Checks-by-size, Deliver-first, Delivery, Fast-checks, Monitoring, Operation, Task-first. Each holds only "moved to SPEC-ID" lines, so `restamp-own` skips it (deliver-first line v110-console-package-other-5). CI's docs check is red for that one cause; the merge waits for goal v110-pointer-stale (not yet approved) and a merge of main.
- Five non-pointer How-to-use pages (Autonomous-sizing, Cheap-checks, Checks-by-size, Deliver-first, Task-first) were STALE earlier in this goal and are not restamped, because the fresh reader failed them for main's wording ("written, not built", old IDs); see the reader's findings above.
- TD3034, five How-to-use pages fixed in 4d77c1c61 (Autonomous-sizing, Checks-by-size, Deliver-first, Task-first, Cheap-checks). "Not built" became built where the code shows it: sizing.py:2 ("CBS-1, ASZ-1"; Autonomous-sizing, Checks-by-size), loop-files.md:1958 (the one_review setting, DLF-1.3; Deliver-first), schedule.py:2 ("TSK-1"; Task-first). Moved ids are named (ASZ-1 now SIZE-1, CBS-1 now SIZE-2, DLF-1 now BDGT-5, TSK-1 now FIRST-1, CHP-1 now COST-1). Cheap-checks keeps "not built" (no code builds it). No requirement text or spec page changed.
- Fresh reader on those 5 pages at 4d77c1c61 (no web, no network), verbatim: "VERDICT How-to-use-Autonomous-sizing: pass / Cheap-checks: pass / Checks-by-size: pass / Deliver-first: pass / Task-first: pass / overall: pass". The tool restamped exactly those 5 (reviews.tsv line 2026-11-30T02:00:30Z, label v110-task-start; the tool takes no free label, TD3034 is named here).
- Later goal, not edited here: How-to-use-Check-in-and-board and How-to-use-Monitoring failed the first reader (Monitoring cites a skills/workflow-monitoring/references/commands.md that does not exist; both pages were edited for this goal's own lines and are not STALE). They are not restamped.
- TD3044 (1): `.loop/kept/--help.tsv` (committed in ea439ab2e, the false stamp of the mistaken `restamp-own --help`) is removed in c7f91f282, one file only; the reviews.tsv line stays as history (dlf v110-task-start-other-1 is the tool bug).
- TD3044 (2): the fresh reader's PASS on the 5 edited How-to-use pages was made at head 4d77c1c61 and its verdict is pasted above; those pages have not changed since, so the restamp (reviews.tsv 02:00:30Z) and its Kept row stand. Merge waits for v110-pointer-stale.
- Findings closed by the operation: 20 and 5 as fix (fresh readers, VERDICT: FIXED); 10, 14, 24, 30 and 33 as not-taken (owner item 164, C553); 26 and 35 fix (owner item 166, C551).
- Finding 30, fixed parts: items 10 (task files for 2, 18, 19), 23 (real-ledger test, edddfe017), 34 (installed-copy test), 36 (one mail per question, 9fa012d43). Later goal a: item 38, a board line for a covered start.
- Finding 33, fixed parts: item 10 (C81, C82 task files). Later goal b: items 16 and 22, a per-gate machine record of mutation proof. Item 43 (the LOOP_ROLE guard is shared, task_start.py) stays named, not changed.
- Finding 5 reader's caveat: v110-task-start itself can't start through task 19's file under CNSL-7 (the amendment row o1142 cites a console C-number and opens no start); it needs a typed `approve start`.
- Finding 35 (94c0cf02e): task_start.py CLEAN is ("clean", "off"), so a scan that says "none" (no name list) or "broken" stores no difference question, mails nothing and prints why; toy cases red first, then green.
- Finding 26's reader (VERDICT: FIXED, no web, no network): `ask_once` has no production caller in `skills`, so the mailing of stored later questions happens in the operation's sender, which that reader did not review.
- Finding 17 is closed as not-taken, beside finding 10: the same gap (task 2's done lines are bound by no hash), owner item 164 via C553, console C564.
- Five How-to-use pages (Autonomous-sizing, Cheap-checks, Checks-by-size, Deliver-first, Task-first) came back STALE after the finding-35 commit (94c0cf02e) touched task_start.py. None of them describes the private-name scan or how questions are stored or mailed, so there is no true line to add; they stay STALE with no edit and no stamp. CI's docs check lists the 10 pointer pages for the known cause (deliver-first line v110-console-package-other-5) and the merge waits for v110-pointer-stale.
