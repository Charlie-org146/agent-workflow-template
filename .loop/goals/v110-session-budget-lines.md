# Task 24 goal 2 (owner approved C550; page task-24-session-token-budget-DRAFT-2026-11-29.md sha256 e6ccff207ad21fd54ef474d1c1beae0a5c8d3b6653032fbd75cd1006c599c025): the session caps and the board.

- Slug: v110-session-budget-lines
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-monitoring/scripts, docs/wiki, dev/toy, .loop/tasks, skills/workflow-docs/scripts/spec_data.tsv, .loop/regression-relevel.tsv
- ETA: 390 active minutes (estimate 312m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a governor past 500k of context, then the board and the check-in say "snapshot and compact", and the session's snapshot is written by the tool.
2. Given a session past 2 times its role's usual tokens per hour, then it is flagged with both figures and goes on.
3. Given the weekly % on pace to run out before its reset, then the check-in says so and names the top 3 sessions by spend, with how each figure was measured.
4. Given BDGT-1, -3, -6, -7 and COST-4 as approved above, then the spec pages carry exactly that text, and each has a test row.
5. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

Task 24 goal 2: every session has a token budget, governors included. Adds `session_budget.py` (context line, hourly flag, weekly pace, board view), one call in the check-in and one in the board views, spec text for BDGT-1, -3, -6, -7 and COST-4, a toy and five regression rows.

- `.loop/tasks/task-24.md` is a byte-for-byte copy of the approved page (sha256 e6ccff207ad21fd54ef474d1c1beae0a5c8d3b6653032fbd75cd1006c599c025); no other edit to it.
- The spec texts are plain, without the page's `**` markers: the bold marked what changed, the words are identical (TD3078). Notes "Adds sessions (task 24, page sha e6ccff20)" on BDGT-1, BDGT-3 and COST-4, which is tagged (Changed) (TD3079).
- The board's Sessions view is written by `board_views.py`, not `board_lines.py` or `board_cards.py`: their card kinds are fixed.
- Weekly pace reads `weekly_pct` and `weekly_reset` from goal 1's readings; with no reset it says "pace unknown: no reset given". weekly_pct and weekly_reset are account-wide and the same on every estimate row, so the weekly line takes one value (the newest row's) and never sums them across rows. A subagent reading counts once under its parent: goal 1's parent rows read only the parent's own transcript (assumption).
- Red-team: the second pass (the rerun) was recorded through plan-record after the fact, on the same plan sha d7962c639e0b6de7729adf7d0481e7f40d5444ef607b7c75b17ce4e208b714cd; the first pass ran at plan time on the same sha.
- Review bugs found and fixed: a reset time with no timezone crashed the check-in; ended sessions were flagged and re-snapshotted forever; a session name could write a snapshot outside its folder; a NaN weekly percent raised; the check-in and board calls were unguarded. A re-read of the fixes passed.
- Leak readers: two ran; one reported two hits by place kind only, a docstring (the home-relative default `~/.workflow-loop`, already public on main) and a commit message (a TD id and a task page path, no absolute path); both judged not leaks by operation-mac. Safety-classes read: none.
- STALE with no true edit: Autonomous-sizing, Cheap-checks, Checks-by-size, Deliver-first, Documentation, Task-first, Monitoring, Operation, Check-in-and-board (pointer pages, named against v110-console-package-other-5), How-to-use-Autonomous-sizing, -Cheap-checks, -Check-in-and-board (task 19's), -Checks-by-size, -Deliver-first, -Documentation, -Operation, -Task-first, and Principles (front door untouched). How-to-use-Monitoring has a true edit.
- `.loop/regression-relevel.tsv` got five appended lines from `regression.py levels --fill`.
- The merge waits for v110-pointer-stale.
- C664 (TD3160/TD3163): the byte copy of the approved page moved to `.loop/task-pages/task-24.md` (sha256 e6ccff207ad2..., unchanged); `.loop/tasks/task-24.md` is now the brief (header lines, Purpose, each goal's done lines quoted byte for byte from the page). The toy adds USERPROFILE beside HOME and reads the page from its new path.
- dev/toy/test-session-budget.py: USERPROFILE beside HOME (:17) and the page read from .loop/task-pages/task-24.md after the move (:112); approved by C711.
- session-budget-no-model: its grep now matches the toy's full line ("PASS: session_budget.py starts no model call and uses no network"), seen red with the toy's check broken (a `socket` comment in session_budget.py); the row and check are this goal's own and never passed, so nothing existing is loosened (TD3227; C716 approves .loop/regression.tsv for this row).
- docs/wiki/spec-BDGT.md: main's What-changed line restored, one new line kept; spec_data.tsv restamped for spec-BDGT and spec-COST (C717, C718).
- An estimate shows its share of the weekly % delta, "~x% of weekly (estimate, by turns × context)" or "(estimate, by turns)", and "estimate, no figure" only with no turns recorded (session_budget.py, toy +5 checks); the BDGT-3 test row reads "shows the figure, marked as an estimate"; spec_data.tsv restamped for spec-BDGT; main 8cf65b35b merged (both sides' rows kept, main's regression-runs.tsv); approved by C735, C736, C737 and C739. How-to-use-Monitoring has a true edit; the other nine STALE pages are left, as before.
- Reader findings (TD3270): the estimate share uses a session's last non-subagent row; a session whose newest row is a report is labelled report ("0k (report)"), never estimate (the page marks only sessions with no report as estimates); shown shares are whole percents split by largest remainder, so they never add to more than the delta. Three toy checks added, none changed.
- A session with only subagent rows gets no line in weekly_pace (it raised IndexError once); one toy check added (TD3270 delta read).
- dev/toy/test-session-budget.py: four checks added for the reader's findings (TD3270), none changed; approved by C748.
- session-budget-weekly: its third grep follows the C739 rename to the toy's full line 'PASS: no turns: estimate, no figure'; approved by C757.
