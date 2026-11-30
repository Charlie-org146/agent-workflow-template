# Every session has a token budget, governors included

- Feature: BDGT-1, BDGT-3, BDGT-6, BDGT-7, COST-4
- Release: v1.1.0
- Goals: v110-session-budget-read, v110-session-budget-lines
- Needs: 
- Replaced by: 
- Source: .loop/task-pages/task-24.md (sha256 e6ccff207ad2)

## Purpose

Task 24: every session, governors included, has a token budget. The reading saves each session's model, effort, context size and tokens with the source named; the caps flag a governor past its context line, a session past twice its role's usual tokens per hour, and a weekly use on pace to run out. The approved page is kept unchanged at .loop/task-pages/task-24.md.

## Done when

Goal v110-session-budget-read:

- 1. Given a running session, when the 15-minute reader runs, then its model, effort, context size and tokens since the last reading are saved, with the source of each figure named (report or estimate).
- 2. Given the reader runs, then it starts no model call (BDGT-4), and a toy shows it is a script.
- 3. Given a platform with no per-session token report, then the figure is marked estimate, never shown as measured.
- 4. The package line.

Goal v110-session-budget-lines:

- 1. Given a governor past `500k` of context, then the board and the check-in say "snapshot and compact", and the session's snapshot is written by the tool.
- 2. Given a session past `2` times its role's usual tokens per hour, then it is flagged with both figures and goes on.
- 3. Given the weekly % on pace to run out before its reset, then the check-in says so and names the top 3 sessions by spend, with how each figure was measured.
- 4. Given BDGT-1, -3, -6, -7 and COST-4 as approved above, then the spec pages carry exactly that text, and each has a test row.
- 5. The package line.
