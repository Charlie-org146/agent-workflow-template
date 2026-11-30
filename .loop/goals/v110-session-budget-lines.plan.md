# Plan: v110-session-budget-lines

Task 24 goal 2 (page `.loop/tasks/task-24.md`, sha256 e6ccff207ad21fd54ef474d1c1beae0a5c8d3b6653032fbd75cd1006c599c025). Input: goal 1's per-session readings (format agreed with w-budget-read through operation-mac before the build). No model call anywhere (BDGT-4).

## Build steps
1. New `skills/workflow-monitoring/scripts/session_budget.py` (pure functions, no model call), under the 20 KB cap:
   `context_line(reading)` (governor past `500k`, worker past `600k` -> "snapshot and compact"), `write_snapshot(root, reading)` (the tool writes the session's snapshot file), `hourly_flag(readings, usual)` (tokens per hour past `2` times the role's measured usual -> a flag with both figures; never stops anything, BDGT-5), `weekly_pace(pct, reset, readings)` (weekly % rising faster than the pace that reaches 100% at the reset -> the three sessions by spend, each with how its figure was measured: report or estimate), `lines(root, at)` returning the check-in lines.
2. `checkin.py`: one call to `session_budget.lines` appended to the output; no trimming (20,111 B file stays as is except that call).
3. `board_lines.py`, `board_cards.py`: a session row per reading (context, tokens per hour, flag) and the COST-4 "session" cost against its budget, from `session_budget`.
4. Spec pages, word for word from the page: `docs/wiki/spec-BDGT.md` (BDGT-1 and BDGT-3 changed; BDGT-6 and BDGT-7 new, with their Measure and Test rows) and `docs/wiki/spec-COST.md` (COST-4 changed + Test row); `skills/workflow-docs/scripts/spec_data.tsv` gains ids BDGT-6, BDGT-7. `Check-in-and-board.md` only if it is not a pointer page; `How-to-use-Check-in-and-board.md` is task 19's: untouched.
5. Toy `dev/toy/test-session-budget.py` (own HOME, no network, no model): (a) governor at 510k -> board and check-in say "snapshot and compact" and the snapshot file exists; worker at 590k does not, at 610k does; (b) a session at 2.5 times its role's usual is flagged with both figures and nothing stops it; (c) weekly % ahead of pace -> check-in names the top 3 with source; estimate marked as estimate; (d) the five texts on the spec pages equal the page's, byte for byte; (e) the module imports no model client.
6. `.loop/regression.tsv`: five rows appended (BDGT-1, BDGT-3, BDGT-6, BDGT-7, COST-4), each seen red by a break that disables its rule. Package line: `package.py --static`, package-rows-tracked, caps.

## Test for each done line
1. Toy (a) and its regression row.
2. Toy (b).
3. Toy (c).
4. Toy (d) and the five rows.
5. Package gate.

## Fixes after the first reads (design B1, eng, red-team B1)
- Wording, fixed here so the toys assert it: context: `<session> (<role>) at <N>k context, past <500k|600k>: snapshot and compact`; flag: `<session> (<role>) <rate>k/h, <2x usual = limit>k/h (usual <u>k/h): flagged, goes on`; weekly: `weekly use <p>% on pace to run out before reset <when>; top 3: <s1> <t1>k (<report|estimate>), <s2> ..., <s3> ...`; no reading: `<session>: no reading`. Units are tokens throughout, COST-4 included. All row-building lives in session_budget.py; checkin.py and board_lines.py get one call each, placed before "Coming up" in the check-in and as a Sessions card (template wording, no chips, not in the ETA queue) on the board; both surfaces are asserted by toy (a). Byte counts of checkin.py and board_lines.py are measured after the edit against the package cap; if over, the call goes in an existing module instead and operation-mac is told.
- Step 4 also updates the `page` sha rows for spec-BDGT.md and spec-COST.md in spec_data.tsv, and rewrites the BDGT-1 and BDGT-3 Measure rows (BDGT-3: governor figures marked estimate count as read-or-marked, not as a miss) and Test rows, plus new rows for BDGT-6, BDGT-7, COST-4. Spec text form: the page's quoted text exactly, with the `**` markers dropped only if operation-mac says the owner meant them as draft emphasis (asked); the tag `(Changed)`/`(New, Sensed)` as on the page.
- Toy (c) adds a not-ahead case (no flag). Toy fixture: readings in the format goal 1 and w-budget-read agree through operation-mac. Out of scope: governors' batched reports (R14 lever 1) and lower effort.
- Each regression row names its own break; the five breaks are one-line `sed` disables, not new code.

Files: skills/workflow-monitoring/scripts/session_budget.py
Files: skills/workflow-monitoring/scripts/checkin.py
Files: skills/workflow-monitoring/scripts/board_lines.py
Files: skills/workflow-monitoring/scripts/board_cards.py
Files: docs/wiki/spec-BDGT.md
Files: docs/wiki/spec-COST.md
Files: skills/workflow-docs/scripts/spec_data.tsv
Files: dev/toy/test-session-budget.py
Files: .loop/regression.tsv
Lines: 330
Gates: package --static, package-rows-tracked, docs check
Classes: none
