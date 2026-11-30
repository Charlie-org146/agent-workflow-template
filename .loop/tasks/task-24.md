# Draft, for the owner's approval only: task 24, every session has a token budget, governors included

Written by operation-top, 2026-11-29 ~18:2x PST, for C542 (owner: "Can you add this one as a rule, and I will start another task for it. I change the specification and features, maybe add a new feature to the token budget principle, because it's really taking a lot of tokens right now."). Not frozen, not started. Nothing here is built until you approve this page.

## Why
At 18:14 PST the weekly limit was 5%, up 4 points in about 45 minutes. The app gives no per-session token count. By context size and model, the three Opus governing sessions spent the most. Each was at 355-415k of context, and each of their many short relay turns re-reads all of it. Workers on Sonnet low were smaller (w-task-start 199k). Today BDGT-1..5 budget steps, goals, tasks and releases, but not sessions. So no line covers the governors (operation-top, operation-mac, operation-pc, console), and they spend the most.

## What it measures and caps, per session
- Measured, per session, every 15 minutes, by a script, never by a model (BDGT-4):
  - its model and effort;
  - its context size;
  - the tokens spent since the last reading, with the source named: the agent's own usage report (BDGT-3) where the platform gives one; otherwise the account's weekly % delta, split by each session's turn count times its context size and marked as an estimate (COST-5).
  - Its role: governor or worker.
- Caps:
  - Context line: a governor past `500k` of context writes its snapshot and is compacted (R14 lever 2, C546: compact, never restart). A worker past `600k` finishes its step, writes its snapshot and is compacted.
  - Session budget: each session's tokens per hour are capped at `2` times its role's measured usual (BDGT-1's rule, applied to sessions). Past it, the session is flagged on the board with both figures. It never stops by itself (BDGT-5).
  - Account line: when the weekly % rises faster than the pace that reaches 100% at the reset, the board says so. The check-in names the top 3 sessions by spend, and governors switch to batched reports only (R14 lever 1).
- Not taken: lower effort for governors (R14 leaves lever 3 out). It can be added later by one line from you.

## Spec lines it changes (requirement text, for your approval)
- BDGT-1 (Changed): "Every step, goal **and session** has a token budget: `2` times its measured usual, never above its ceiling in the settings. Spend past a budget is flagged with both figures."
- BDGT-3 (Changed): "Tokens are read from the agent's own usage report, for every session a step starts **and every governing session**. Where no per-session report exists, the figure is an estimate and is marked as one."
- BDGT-6 (New): "A session past its context line (`500k` for a governor, `600k` for a worker) writes its snapshot and is compacted, with nothing lost (MACH-3)."
- BDGT-7 (New, Sensed): "When the account's weekly use is on pace to run out before its reset, the board says so and names the three sessions that spent most, with how each figure was measured."
- COST-4 (Changed): "The board shows what each goal, task, release **and session** has cost so far, against its budget."

## Goals and done lines
Goal 1, `v110-session-budget-read`: the reading.
1. Given a running session, when the 15-minute reader runs, then its model, effort, context size and tokens since the last reading are saved, with the source of each figure named (report or estimate).
2. Given the reader runs, then it starts no model call (BDGT-4), and a toy shows it is a script.
3. Given a platform with no per-session token report, then the figure is marked estimate, never shown as measured.
4. The package line.

Goal 2, `v110-session-budget-lines`: the caps and the board.
1. Given a governor past `500k` of context, then the board and the check-in say "snapshot and compact", and the session's snapshot is written by the tool.
2. Given a session past `2` times its role's usual tokens per hour, then it is flagged with both figures and goes on.
3. Given the weekly % on pace to run out before its reset, then the check-in says so and names the top 3 sessions by spend, with how each figure was measured.
4. Given BDGT-1, -3, -6, -7 and COST-4 as approved above, then the spec pages carry exactly that text, and each has a test row.
5. The package line.

## Size and order
Goal 1 is small: one script plus a toy. Goal 2 is medium: the board, check-in and spec pages. Both run after task 23 and the open task 21 goals, unless you place them first. Under R11 they can freeze now and plan in parallel, and their builds wait only on file overlap. The board files overlap 2c and 2f, so their builds go after those merge.

## Your answer
- "approve task 24 as drafted": the Mac freezes goal 1 and goal 2 and sends you their start lines.
- Or change any line above. The requirement texts are yours.
