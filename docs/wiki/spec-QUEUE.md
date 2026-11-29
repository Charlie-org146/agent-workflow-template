# Merge queue: a green pull request reaches main without waiting on the others
Principle: 3 Fast

Principle 3, Fast · approved by you on 11-24 · 1 of 1 tools adopted, 1 in use today

*What it is:* Part of a goal's merge step, run by GitHub.

### Problem

- Tests ran on the PR and again in the merge queue, and PRs could open only one at a time.
- A merge shouldn't send every other ready pull request back to test again.

### Where it runs

| Where | What happens there |
|---|---|
| At the end of a goal's pull request step | The pull request opens, and enters the queue when its checks pass. |
| In a goal's merge step | GitHub's merge queue tests several pull requests together and merges them into main. |

### Functional requirements

- **QUEUE-1** (Reviewed) A green PR enters the merge queue at once, and the queue tests several PRs together on the merged result.
- **QUEUE-2** (Changed) A merge never makes another ready PR re-test.
  - *What changed:* The second half of your DEL-27.4, as its own statement.

### Non-functional requirements

- **QUEUE-3** (Changed, Fast) A PR opens within `1 minute`, and any number of goals can open PRs at once.
  - *What changed:* Your DEL-27.1, with the number moved to a setting.
- **QUEUE-4** (Changed, Fast) A green PR reaches main within `10 minutes`.
  - *What changed:* The first half of your DEL-27.4, with the number moved to a setting.

### Non-goals

- It doesn't decide what a merge waits for: GOAL-2 does, and the full test set never blocks it.
- It doesn't cut a release (Releases does).
- It doesn't let anything into main another way (Guards).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| QUEUE-1 | Green PRs waiting outside the queue past `2 minutes`. | 0 | Not measured yet. |
| QUEUE-2 | Ready PRs re-tested because another PR merged. | 0 | Not measured yet. |
| QUEUE-3 | PR openings over their limit or waiting in line. | 0 | Not measured yet. |
| QUEUE-4 | Green-to-main time over its limit. | 0 | On #5880 the queue took 23 minutes. The queue waits 5 minutes for more entries before it merges. |

### Tests

| ID | Test |
|---|---|
| QUEUE-1 | A green PR is in the queue within `2 minutes`. |
| QUEUE-2 | A merge leaves another ready PR's checks in place. |
| QUEUE-3 | Two goals open PRs at the same moment; both open. |
| QUEUE-4 | A green PR in a quiet queue reaches main within the limit. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `queue_entry_limit` | 2 minutes | A green pull request is in the queue within this. |
| `pr_open_limit` | 1 minute | A pull request opens within this. |
| `merge_limit` | 10 minutes | A green pull request reaches main within this. |

### Reference

- adopted: [GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) Tests several pull requests together and merges them. In use today.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
