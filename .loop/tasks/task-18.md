# The whole picture

- Feature: task 18
- Release: v1.1.0
- Goals: v110-plan-by-size, v110-board-views, v110-system-map, v110-task-end-decisions
- Needs: 
- Replaced by: 
- Source: task-18-the-whole-picture-2026-11-27.md (sha256 e9ef9d2185c8), owner o1154
- Record: o1095, the record done line 8 names; o1154, on the Page line, is the later re-approval of the same page (sha256 e9ef9d2185c8)
- Page: task-18 page | e9ef9d2185c846b180c50ea688872d65280052fc2f25dec8710a85bdbbe83072 | o1154
- Lines v110-plan-by-size: ["1. Given `review_depth` as shipped, when a small goal's plan step starts, then it is told to run the forms its row of the size table lists; and when a large goal's starts, or any goal touching a safety class, then it is told to run them in full and a shorter run is refused.", "2. The plan step's instructions state the round rule in REVW-5's words: the reviews once, at most `plan_fix_reads` reads of fixes on the changes only, and wording findings as build notes.", "3. The standard package line."]
- Lines v110-board-views: ["1. Given a toy repo with one release, two tasks and three goals, when the board refresh runs, then the board holds one card for each, showing its state and whose ETA it is, each goal's card names its task and its machine, and the views by release, by task and by goal each list those cards grouped that way.", "2. A goal's card shows every line the board showed for that goal before, such as its step minutes, a missed or late mark with its cause, and the limit that holds it back.", "3. The refresh makes no model call, and a second run with nothing changed writes nothing.", "4. A card whose state is older than `board_max_age` shows as stale.", "5. Given text the private-name scan refuses, when the refresh would send it, then nothing is sent, and the refusal names the place without the word.", "6. Given a check-in due with nothing changed since the last one, then none is sent; given a change, then one is sent, and no two are closer than `checkin_every`.", "7. Given a second toy repo that adopted the template, when its refresh runs, then its cards go to its own board.", "8. The standard package line."]
- Lines v110-system-map: ["1. Given a map file that names two systems, when Home is generated, then it shows one map for each, with a box for each feature the file places there and an arrow for each flow it lists, and no part of the picture is typed by hand.", "2. Given a feature page that is in no box, or in two, when the docs check runs, then it fails and names the page.", "3. Given an open goal recorded as changing a feature, when Home refreshes, then that feature's box and its line in Home's list show the goal and its task, and the mark is gone within `5 minutes` of the goal merging.", "4. The refresh makes no model call and opens no pull request.", "5. The standard package line."]
- Lines v110-task-end-decisions: ["1. Given a task whose last goal merged, when the task-end step runs, then one list holds every decision record of its goals, every decision the operation session recorded for it and every owner record made during it, grouped by feature, each saying what it would change: nothing, a new requirement, or a change to a named one with the proposed text.", "2. Given a record marked as a change with no requirement ID or no proposed text, when it's written, then it's refused and the message names what's missing.", "3. Given my answer to an entry, approve or reject with a reason, when it's recorded, then an approved entry's text is in one pull request for its feature's page, and a rejected one is closed with my reason.", "4. Given a task-end list with open entries, when the next task's goal is ready, then it starts.", "5. Given open entries for a feature, when Home refreshes, then that feature's line shows their count.", "6. The standard package line."]

## Purpose

Task 18's approval record: the page the owner approved (o1154). Only the page hash, the record id, the goal slugs and the approved done lines are kept here; the page copy is kept outside the repo on the Mac (config key task_page_copies in the Mac-local config, a sha256 to path map). A checkout without it opens nothing and takes typed starts.

## Done when

Goal v110-plan-by-size:

- 1. Given `review_depth` as shipped, when a small goal's plan step starts, then it is told to run the forms its row of the size table lists; and when a large goal's starts, or any goal touching a safety class, then it is told to run them in full and a shorter run is refused.
- 2. The plan step's instructions state the round rule in REVW-5's words: the reviews once, at most `plan_fix_reads` reads of fixes on the changes only, and wording findings as build notes.
- 3. The standard package line.

Goal v110-board-views:

- 1. Given a toy repo with one release, two tasks and three goals, when the board refresh runs, then the board holds one card for each, showing its state and whose ETA it is, each goal's card names its task and its machine, and the views by release, by task and by goal each list those cards grouped that way.
- 2. A goal's card shows every line the board showed for that goal before, such as its step minutes, a missed or late mark with its cause, and the limit that holds it back.
- 3. The refresh makes no model call, and a second run with nothing changed writes nothing.
- 4. A card whose state is older than `board_max_age` shows as stale.
- 5. Given text the private-name scan refuses, when the refresh would send it, then nothing is sent, and the refusal names the place without the word.
- 6. Given a check-in due with nothing changed since the last one, then none is sent; given a change, then one is sent, and no two are closer than `checkin_every`.
- 7. Given a second toy repo that adopted the template, when its refresh runs, then its cards go to its own board.
- 8. The standard package line.

Goal v110-system-map:

- 1. Given a map file that names two systems, when Home is generated, then it shows one map for each, with a box for each feature the file places there and an arrow for each flow it lists, and no part of the picture is typed by hand.
- 2. Given a feature page that is in no box, or in two, when the docs check runs, then it fails and names the page.
- 3. Given an open goal recorded as changing a feature, when Home refreshes, then that feature's box and its line in Home's list show the goal and its task, and the mark is gone within `5 minutes` of the goal merging.
- 4. The refresh makes no model call and opens no pull request.
- 5. The standard package line.

Goal v110-task-end-decisions:

- 1. Given a task whose last goal merged, when the task-end step runs, then one list holds every decision record of its goals, every decision the operation session recorded for it and every owner record made during it, grouped by feature, each saying what it would change: nothing, a new requirement, or a change to a named one with the proposed text.
- 2. Given a record marked as a change with no requirement ID or no proposed text, when it's written, then it's refused and the message names what's missing.
- 3. Given my answer to an entry, approve or reject with a reason, when it's recorded, then an approved entry's text is in one pull request for its feature's page, and a rejected one is closed with my reason.
- 4. Given a task-end list with open entries, when the next task's goal is ready, then it starts.
- 5. Given open entries for a feature, when Home refreshes, then that feature's line shows their count.
- 6. The standard package line.
