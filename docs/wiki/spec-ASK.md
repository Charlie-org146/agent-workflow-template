# Questions: when it needs me, it asks one clear question
Principle: 8 Autonomous and human-friendly

Principle 8, Autonomous and human-friendly · approved by you on 11-24 · 1 of 1 tools adopted, 1 in use today

*What it is:* A form every question follows, shown on the board and in the check-in.

### Problem

- I'm asked about things I don't need to decide.
- Too many questions name a file, a tool, a flag or a setting, which I shouldn't have to know.

### Where it runs

| Where | What happens there |
|---|---|
| Whenever a decision is mine | A goal at a safety class, a task at its limit, a major at its cut. |
| On the board | It shows first, under Your move, as an item assigned to me on GitHub. |
| In the check-in | It opens the check-in until I answer. |

### Functional requirements

- **ASK-1** (New) My decisions wait for me. Everything else the loop decides by itself, numbers and lists for me, and a merge waits only on a gate I set.
- **ASK-2** (New) Every question to me is one decision in plain words, with a recommendation, the exact words or button that answers it, and what happens if I don't answer.
- **ASK-3** (New) Questions are numbered and never asked twice.
- **ASK-4** (New) Each question is an item assigned to me on GitHub, so the board lists it first, under Your move, until I answer.

### Non-functional requirements

- **ASK-5** (New, Autonomous) No question asks me about a file, a tool, a flag or a setting.

### Non-goals

- It doesn't decide what is mine to decide (Safety classes and Deliver first do).
- It doesn't state the share of goals that ask me nothing (GOAL-8 does).
- It never asks the same thing through a second session.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| ASK-1 | Questions to me about a choice that wasn't mine. | 0 | The pull-request-tool fix needed four answers from me on 11-23. |
| ASK-2 | Questions with no recommendation or no answer words. | 0 | Not measured yet. |
| ASK-3 | Questions asked twice. | 0 | Not measured yet. |
| ASK-4 | Open questions that don't show under Your move. | 0 | Questions reach me in chat and in the check-in. |
| ASK-5 | Questions to me that name a file, a tool, a flag or a setting. | 0 | About 10 on 11-23. |

### Tests

| ID | Test |
|---|---|
| ASK-1 | What the loop decided for me is listed, each decision numbered. |
| ASK-1 | A process choice never reaches me as a question. |
| ASK-2 | A question with no recommendation is blocked by the check-in hook. |
| ASK-2 | An unanswered question says what happens next, and that happens. |
| ASK-3 | A question already answered is never asked again. |
| ASK-4 | A question shows under Your move until I answer it. |
| ASK-4 | My answer on the item closes the question. |
| ASK-5 | A question that names a file or a flag is rewritten in plain words before it reaches me. |

### Settings

- This feature names no setting.

### Reference

- adopted: [GitHub issues and pull requests: assignees](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/assigning-issues-and-pull-requests-to-other-github-users) A question is an item assigned to me on GitHub. In use today.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
