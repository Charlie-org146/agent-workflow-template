# Findings: whatever falls short is one tracked issue until it's settled
Principle: 9 Self-improving

Principle 9, Self-improving · text approved by you on 11-24, moved here from Sensed on 11-25 · 1 of 2 tools adopted, 1 in use today

*What it is:* A rule every check follows, kept on GitHub.

### Problem

- A failure that is seen and not written down comes back.
- The same break gets reported again in new words, and I can't tell what is still open.

### Where it runs

| Where | What happens there |
|---|---|
| Wherever a check fails | Tests, health, the reviewer, the red team and a goal's own steps each file what they find. |
| On GitHub | Each finding is an issue on its feature's Backlog milestone. |
| In a check-in | A correction is made where the wrong statement was made. |
| At a release cut | A major needs no open issue (RLS-1). |

### Functional requirements

- **FIND-1** (New) Each finding, failing test or unfixed goal finding is one GitHub issue with its evidence, on its feature's Backlog milestone, until it's settled.
- **FIND-2** (New) The same finding seen again adds to its issue. It never opens a second one.
- **FIND-3** (New) A wrong statement, a missed ETA or a skipped gate is a finding too. It's corrected where it was made, and the correction says what was said, what was true, the cause and the action.
- **FIND-4** (New) A finding is settled only by a fix goal that closes its issue, or by my word. An issue closed any other way is reopened.

### Non-functional requirements

- **FIND-5** (New, Sensed) Everything the loop tells me carries what it was read from and its clock time.

### Non-goals

- It doesn't find anything itself. The checks do.
- It doesn't fix a finding. A fix is a goal (Goals).
- It doesn't file the cause of a goal's failed step twice: GOAL-5 covers those, by this same rule.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| FIND-1 | Findings with no issue. | 0 | Not measured yet. Each feature has a Backlog milestone on GitHub. |
| FIND-2 | Findings filed more than once. | 0 | Not measured yet. |
| FIND-3 | Wrong statements with no correction on record. | 0 | On 11-23 one claim to me was wrong: an item reported as filed had only been logged. |
| FIND-4 | Issues closed with no fix and no word of mine. | 0 | Not measured yet. |
| FIND-5 | Claims with no source or no clock time. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| FIND-1 | A failing test opens one issue with its evidence. |
| FIND-1 | A health failure opens one issue on its feature's Backlog milestone. |
| FIND-2 | A second failure of the same test adds a comment to the same issue. |
| FIND-3 | A missed ETA opens a finding with its cause. |
| FIND-3 | A correction quotes the wrong statement and says what was true. |
| FIND-4 | An issue closed with no linked fix and no word of mine is reopened. |
| FIND-5 | A claim with no source or no clock time is blocked by the check-in hook. |
| FIND-5 | A time in a report is read from the clock, never typed. |
| FIND-5 | An ETA says who made it, when, and the measured runs it comes from. |

### Settings

- This feature names no setting.

### Reference

- adopted: [GitHub issues and milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones) Every finding is one issue on a Backlog milestone. In use today.
- adapted: [Google SRE postmortem action items](https://research.google/pubs/pub45906/) Whatever falls short becomes tracked work.

### Revisions

- Draft 3, 2026-11-25: moved from Sensed to principle 9, Self-improving. No requirement changed. The move is not approved.
- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
