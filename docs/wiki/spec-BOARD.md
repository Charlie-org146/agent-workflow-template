# Board and check-in: one place shows where everything stands
Principle: 8 Autonomous and human-friendly

Principle 8, Autonomous and human-friendly · approved by you on 11-24 · 1 of 2 tools adopted, 0 in use today

*What it is:* A GitHub Project that is always on, and a check-in routine in the operation session.

### Problem

- I can't see at a glance where everything stands.
- A check-in in a new layout each time makes me hunt for what slipped.

### Where it runs

| Where | What happens there |
|---|---|
| On GitHub, all the time | The board is a private GitHub Project of the issues and pull requests themselves. |
| In the operation session | A check-in goes out in the same order as the board, by one email stream. |
| In every check-in reply | A hook blocks a reply in any other layout. |

### Functional requirements

- **BOARD-1** (New) One board, a private GitHub Project, shows where everything stands, in these sections and this order: Your move, Red team, Release goals, Merge queue, Task queue, Workers, Shipped.
- **BOARD-2** (New) Every item is a card with its state and whose ETA it is. A release goal shows one line, one bar, an ETA and at most `5` steps.
- **BOARD-3** (New) A check-in follows the board's order and opens with what slipped. A hook blocks a check-in reply in any other layout.
- **BOARD-4** (New) Each check-in email has a plain-text body that reads on a phone and an attached HTML version with tables; both carry the same sections, marked with the same emoji headings. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals with progress and ETAs. I answer by reply.
- **BOARD-6** (New) The Viewer, one generated page for each repo, shows three levels: every principle, its features, and each feature's whole page, every section of it as FEAT-1 lists, with each requirement's built, tested and visible marks and each section's checked count.

### Non-functional requirements

- **BOARD-5** (New, Sensed) No state on the board is older than `5 minutes`, and each card says when it was read.

### Non-goals

- It doesn't hold a goal's state itself: the issue and the pull request do (GOAL-3).
- It doesn't ask questions (Questions does). It shows them first.
- It doesn't schedule (Operation and Task first do).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| BOARD-1 | Things in flight that the board doesn't show. | 0 | The board is home-made. |
| BOARD-2 | Items on the board with no state, or no owner of the ETA. | 0 | Not measured yet. |
| BOARD-3 | Check-ins in another layout. | 0 | Not measured yet. |
| BOARD-4 | Check-ins I couldn't answer by reply. | 0 | Not measured yet. |
| BOARD-5 | Cards older than the limit that don't show as stale. | 0 | Not measured yet. |
| BOARD-6 | Feature page sections missing from the Viewer. | 0 | The Viewer shows shortened requirement lines only. |

### Tests

| ID | Test |
|---|---|
| BOARD-1 | The Merge queue section is read from GitHub's merge queue. |
| BOARD-1 | The Red team section shows the latest RAID log and a verdict for each principle. |
| BOARD-1 | Only I and the loop can open the board. |
| BOARD-2 | Every card shows a state and whose ETA it is. |
| BOARD-2 | No section is a table or a plain list. |
| BOARD-3 | A check-in reply in any other layout is blocked by the hook. |
| BOARD-3 | A check-in with a missed ETA opens with it. |
| BOARD-4 | A reply to a check-in email reaches the operation session as my answer. |
| BOARD-5 | A card whose state is older than the limit shows as stale. |
| BOARD-6 | A feature page with a Problem, Non-goals, metrics and tests shows every section in the Viewer. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `board_steps_max` | 5 | The most steps a release goal shows on the board. |
| `board_max_age` | 5 minutes | A card older than this shows as stale. |

### Reference

- adopted: [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects) The board. Not in use yet.
- own: [PagerDuty](https://support.pagerduty.com/docs/sms-notifications) The check-in is home-made: one email stream, answered by reply.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
