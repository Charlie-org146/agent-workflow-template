# Reviewer: a fresh pair of eyes passes every plan and every claim of done
Principle: 2 Sensed

Principle 2, Sensed · approved by you on 11-24 · 1 of 3 tools adopted, 1 in use today

*What it is:* Part of a goal's steps. It has no command of its own.

### Problem

- The session that built something is the worst judge of whether it's done.
- On 11-23 a report said an item was filed when it had only been logged, and I only knew because I asked.

### Where it runs

| Where | What happens there |
|---|---|
| In a goal's plan step | It passes the plan before the build starts. |
| Before a goal's pull request merges | It passes the report that the done lines are met. |
| When a task or a release is reported done | It passes that report against the task's brief or the release's gate. |

### Functional requirements

- **REVW-1** (New) A fresh-context reviewer is a gate, not a report. It passes every plan before build and every report that claims done, and nothing it hasn't passed goes on.
- **REVW-2** (New) The reviewer starts with no context from the session it reviews. It reads only the goal's issue, its done lines, the change and the pages, and it never edits what it reviews.
- **REVW-3** (New) Each review ends as pass or fail, recorded on the goal's pull request with its reasons. A fail lists the gaps, and the work returns to the step that owns them.

### Non-functional requirements

- **REVW-4** (Reviewed, Fast) A plan's reviews run side by side, and the plan is ready when the slowest finishes.

### Non-goals

- It doesn't look at the live operation (Red team does).
- It doesn't decide which reviews a goal's size needs (Checks by size does).
- It doesn't replace my approval of what I write (FEAT-4).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| REVW-1 | Plans built and done reports accepted with no reviewer pass. | 0 | Not measured yet. |
| REVW-2 | Reviews run inside the session that did the work. | 0 | Not measured yet. |
| REVW-3 | Reviews with no recorded verdict or no reasons. | 0 | The pull request lists each review's verdict in one line. |
| REVW-4 | A plan's time beyond its slowest review. | At most `5 minutes` | The reviews run one after another. |

### Tests

| ID | Test |
|---|---|
| REVW-1 | A plan with no reviewer pass can't start its build. |
| REVW-1 | A report that claims done with no reviewer pass is refused. |
| REVW-2 | A review started inside the builder's session is refused. |
| REVW-2 | A reviewer that tries to edit the change is stopped. |
| REVW-3 | A failed review lists each gap, and the goal goes back to build. |
| REVW-3 | A verdict with no reason is refused. |
| REVW-4 | Three stand-in reviews of 2, 4 and 6 minutes produce a ready plan in under 8 minutes. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `review_overhead_limit` | 5 minutes | The most a plan may take beyond its slowest review. |

### Reference

- adopted: [GitHub pull requests](https://docs.github.com/en/pull-requests) Each verdict is recorded on the goal's pull request. In use today.
- adapted: [IEEE 1012 independent verification](https://standards.ieee.org/ieee/1012/7324) The reviewer is independent of the work it reviews.
- adapted: [Google engineering practices: speed of code reviews](https://google.github.io/eng-practices/review/reviewer/speed.html) A review has a time limit, because a slow one holds everything.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
