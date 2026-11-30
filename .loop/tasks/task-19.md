# The console

- Feature: CNSL-1, CNSL-2, CNSL-3, CNSL-4, CNSL-5, CNSL-6, CNSL-7, CNSL-8, CNSL-9, CNSL-10
- Release: v1.1.0
- Goals: v110-console-package, v110-task-start, v110-console-rules, v110-console-records, v110-console-pages
- Needs: 
- Replaced by: 
- Source: task-19-the-console-2026-11-27.md (sha256 438418f35a7e), owner o1124
- Page: task-19 page | 438418f35a7ed1c6e1c1d7a811dd4ff8e50028eb60f76e6fc535d3fdb0110c05 | o1124
- Page: task-19 change draft | 745dc6504023e75d79d51c621942d75b034860373d4d3cf4fe1cb73f88a69883 | o1142 | adds: v110-task-start
- Lines v110-console-package: ["1. Given a repo with the package, when the console start command runs, then it prints the console's brief: its rules page with both lists, the four routines with their schedules and instructions, and the places of its records, its rules and its timer log, all naming that repo's own files.", "2. Given the rule check run in a repo, then it prints one line each for S1, S2, P1, P2, P3 and T2 with \u2713 or \u2717 and the number from the settings, reads only that repo's records and GitHub, makes no model call and writes nothing.", "3. Given a goal with no commit, step or report for longer than the setting, when the rule check runs, then P1 names it; and given a step past its usual time times `late_factor`, then P2 names it.", "4. Given a check-in that leaves a rule out of its rules block, when it is sent, then the check-in hook blocks it.", "5. Given a console timer log whose last gate-check line is older than `30 minutes`, when health runs, then it fails and names the console.", "6. Given two machines, when each runs the rule check on its own records and sends the lines with its status, then the check-in shows the goals of both.", "7. Given a second toy repo that adopted the template, when its start command and its rule check run, then they read its own files.", "8. The standard package line."]
- Lines v110-console-rules: ["1. Given a rules file with a rule that pauses a goal, when any step of that goal is asked for (plan, build, review, test, ship, pull request or merge), then the tool refuses, changes nothing, and names the rule and its record.", "2. Given a rule added, changed or removed with no record of mine, or with a record that is not in the ledger, then it is refused and nothing is written.", "3. Given a rule in my words that the console has worked out into goals, then the file holds my words, the record, and the goals it pauses or lets run, and one list command prints them.", "4. Given the rules file, when the rule check runs, then S1 shows \u2713 only if no paused goal's branch has moved since its rule was recorded.", "5. The standard package line."]
- Lines v110-console-records: ["1. Given a question on the form, when the console records REFUSED, ANSWERED or OWNER, then one numbered record holds the question, the answer, the line it rests on and what it would change in the spec; a record with no such line is refused; and a question already recorded returns the earlier record.", "2. Given a question that touches a safety class, the text of a requirement, what a feature promises, a task's done lines or order, or the cut, when the console tries to record ANSWERED, then the tool refuses it and says it is mine.", "3. Given a goal whose done lines carry my record in its task and whose start review found no safety class, when the console records its start, then the start gate opens and the record names the console. Given a safety class, or done lines with no record of mine, then the console's start is refused.", "4. Given a plan whose remaining findings were filed under the review cap, when the console accepts them, then the plan records; a finding on my list is refused and comes to me.", "5. Given a test or row change with a fresh reader's verdict of no loss and a result seen failing first, when the console accepts it, then the tool takes the change; without either, it is refused, and no question about it reaches me.", "6. Given a console record offered anywhere else that a tool wants my typed words, or written into the ledger as mine, then it is refused.", "7. Given the same thing refused `console_refusals` times, then the next one is passed to me as one question.", "8. Given a task's end, then the task-end list holds the console's records since the task began, the counts refused, answered and passed to me, each line I typed sorted under one of the five moments, and one line that accepts all the records.", "9. The standard package line."]
- Lines v110-console-pages: ["1. The Console page is one docs/wiki source file whose requirement text reads word for word as approved here: CNSL-1 to CNSL-10, the five moments, the rules and the routines.", "2. The nine changed lines read word for word as approved here: OPER-1, OPER-2, OPER-3, ASK-1, RED-2, RED-3, RED-4, BOARD-3 and DCID-1; and the start review's two exceptions are on the Deliver first page.", "3. Each changed page's Revisions has one new line naming this task and my record.", "4. Every CNSL requirement links to at least one test row, and the docs check passes.", "5. The standard package line."]
- Lines v110-task-start: ["1. Given a task file that carries my approval record, the page's sha256, each goal's done lines and the listed safety items, when a goal of that task is frozen and its turn comes, then it starts with no line from me, and its `start_answer` names the task's record.", "2. Given a goal whose frozen done lines differ from the page's lines for it, then one question names the difference and the goal doesn't build until it is answered.", "3. Given start items, some on the page and some not, then only the missing items are asked, numbered under their own code, and the listed ones need no answer.", "4. Given a safety class found after the start that the page didn't list, then one question is sent for that item, once; that part is held and pr and merge refuse while it is open; the task's other goals go on.", "5. Given a goal with no task file, or with deliver-first off for its task, then it still needs `approve start <slug> <code>`, as today.", "6. Given a task file whose sha256 doesn't match the one in my record, or a record that isn't in the ledger, then no start opens on it.", "7. Given a console record offered to open a start, then it is refused (CNSL-7 as changed).", "8. Task files for tasks 2, 18 and 19 carry their records (o1095, o1124, and task 2's), with the `one_review` setting text as drafted.", "9. The standard package line."]
- Safety items: 

## Purpose

Task 19's approval record: the page the owner approved (o1124) and the change draft that adds goal v110-task-start (o1142). Only the page hashes, record ids, goal slugs and approved done lines are kept here; the page copies are kept outside the repo on the Mac (config key task_page_copies in the Mac-local config, a sha256 to path map). A checkout without them opens nothing and takes typed starts.

## Done when

Goal v110-console-package:

- 1. Given a repo with the package, when the console start command runs, then it prints the console's brief: its rules page with both lists, the four routines with their schedules and instructions, and the places of its records, its rules and its timer log, all naming that repo's own files.
- 2. Given the rule check run in a repo, then it prints one line each for S1, S2, P1, P2, P3 and T2 with ✓ or ✗ and the number from the settings, reads only that repo's records and GitHub, makes no model call and writes nothing.
- 3. Given a goal with no commit, step or report for longer than the setting, when the rule check runs, then P1 names it; and given a step past its usual time times `late_factor`, then P2 names it.
- 4. Given a check-in that leaves a rule out of its rules block, when it is sent, then the check-in hook blocks it.
- 5. Given a console timer log whose last gate-check line is older than `30 minutes`, when health runs, then it fails and names the console.
- 6. Given two machines, when each runs the rule check on its own records and sends the lines with its status, then the check-in shows the goals of both.
- 7. Given a second toy repo that adopted the template, when its start command and its rule check run, then they read its own files.
- 8. The standard package line.

Goal v110-console-rules:

- 1. Given a rules file with a rule that pauses a goal, when any step of that goal is asked for (plan, build, review, test, ship, pull request or merge), then the tool refuses, changes nothing, and names the rule and its record.
- 2. Given a rule added, changed or removed with no record of mine, or with a record that is not in the ledger, then it is refused and nothing is written.
- 3. Given a rule in my words that the console has worked out into goals, then the file holds my words, the record, and the goals it pauses or lets run, and one list command prints them.
- 4. Given the rules file, when the rule check runs, then S1 shows ✓ only if no paused goal's branch has moved since its rule was recorded.
- 5. The standard package line.

Goal v110-console-records:

- 1. Given a question on the form, when the console records REFUSED, ANSWERED or OWNER, then one numbered record holds the question, the answer, the line it rests on and what it would change in the spec; a record with no such line is refused; and a question already recorded returns the earlier record.
- 2. Given a question that touches a safety class, the text of a requirement, what a feature promises, a task's done lines or order, or the cut, when the console tries to record ANSWERED, then the tool refuses it and says it is mine.
- 3. Given a goal whose done lines carry my record in its task and whose start review found no safety class, when the console records its start, then the start gate opens and the record names the console. Given a safety class, or done lines with no record of mine, then the console's start is refused.
- 4. Given a plan whose remaining findings were filed under the review cap, when the console accepts them, then the plan records; a finding on my list is refused and comes to me.
- 5. Given a test or row change with a fresh reader's verdict of no loss and a result seen failing first, when the console accepts it, then the tool takes the change; without either, it is refused, and no question about it reaches me.
- 6. Given a console record offered anywhere else that a tool wants my typed words, or written into the ledger as mine, then it is refused.
- 7. Given the same thing refused `console_refusals` times, then the next one is passed to me as one question.
- 8. Given a task's end, then the task-end list holds the console's records since the task began, the counts refused, answered and passed to me, each line I typed sorted under one of the five moments, and one line that accepts all the records.
- 9. The standard package line.

Goal v110-console-pages:

- 1. The Console page is one docs/wiki source file whose requirement text reads word for word as approved here: CNSL-1 to CNSL-10, the five moments, the rules and the routines.
- 2. The nine changed lines read word for word as approved here: OPER-1, OPER-2, OPER-3, ASK-1, RED-2, RED-3, RED-4, BOARD-3 and DCID-1; and the start review's two exceptions are on the Deliver first page.
- 3. Each changed page's Revisions has one new line naming this task and my record.
- 4. Every CNSL requirement links to at least one test row, and the docs check passes.
- 5. The standard package line.

Goal v110-task-start:

- 1. Given a task file that carries my approval record, the page's sha256, each goal's done lines and the listed safety items, when a goal of that task is frozen and its turn comes, then it starts with no line from me, and its `start_answer` names the task's record.
- 2. Given a goal whose frozen done lines differ from the page's lines for it, then one question names the difference and the goal doesn't build until it is answered.
- 3. Given start items, some on the page and some not, then only the missing items are asked, numbered under their own code, and the listed ones need no answer.
- 4. Given a safety class found after the start that the page didn't list, then one question is sent for that item, once; that part is held and pr and merge refuse while it is open; the task's other goals go on.
- 5. Given a goal with no task file, or with deliver-first off for its task, then it still needs `approve start <slug> <code>`, as today.
- 6. Given a task file whose sha256 doesn't match the one in my record, or a record that isn't in the ledger, then no start opens on it.
- 7. Given a console record offered to open a start, then it is refused (CNSL-7 as changed).
- 8. Task files for tasks 2, 18 and 19 carry their records (o1095, o1124, and task 2's), with the `one_review` setting text as drafted.
- 9. The standard package line.
