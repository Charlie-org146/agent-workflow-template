# Pull request tests: only what the change reaches, in parallel, on GitHub
Principle: 3 Fast

Principle 3, Fast · approved by you on 11-24 · 2 of 4 tools adopted, 2 in use today

*What it is:* Part of a goal's pull request step, run by GitHub Actions.

### Problem

- A PR's tests took about 21 minutes, and a test cut for time still showed green (#5757).
- A change to one script shouldn't wait for the tests of every other script.

### Where it runs

| Where | What happens there |
|---|---|
| In a goal's pull request | GitHub Actions runs the reached tests as parallel jobs when the pull request opens, and on every push to it. |
| In the merge queue | The same reached tests are the checks a pull request needs to get in (GOAL-2). |

### Functional requirements

- **PRTS-1** (Reviewed) A PR runs only the tests its change reaches, chosen by the standard affected-test method, and never fewer than that.
- **PRTS-2** (Reviewed) Results for unchanged inputs are reused from the cache, never re-run.
- **PRTS-3** (Reviewed) A test cut for time, or not run, fails the checks and names the test and its time. Green means every chosen test ran and passed.

### Non-functional requirements

- **PRTS-4** (Changed, Fast) Tests run as parallel jobs in GitHub Actions, split so each job finishes within `15 minutes`.
  - *What changed:* Your DEL-26.1. Names GitHub Actions, and the limit is a setting.

### Non-goals

- It doesn't run the full test set (Tests does, on main and at a release).
- It doesn't decide what a merge waits for (GOAL-2 does).
- It sends nothing private to GitHub: Actions runs with an empty private list (Private-name scan).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| PRTS-1 | Reached tests skipped. | 0 | Pull requests already run the tests their change reaches. |
| PRTS-2 | Tests re-run with unchanged inputs. | 0 | The workflow restores and saves a cache. |
| PRTS-3 | Green runs with a cut or missing test. | 0 | Not measured yet. #5757 was a green run with a cut test. |
| PRTS-4 | PR test runs over their limit. | 0 | On #5880 the test jobs took 10 to 13 minutes each. |

### Tests

| ID | Test |
|---|---|
| PRTS-1 | A change to one script runs that script's tests and nothing unrelated. |
| PRTS-2 | Rerunning a PR with no change reuses every result. |
| PRTS-3 | A toy job with one test over its limit doesn't end green. |
| PRTS-4 | A PR's tests finish within the limit, split across jobs. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `pr_test_limit` | 15 minutes | Each job of a pull request's tests finishes within this. |

### Reference

- adopted: [GitHub Actions matrix jobs](https://docs.github.com/en/actions/using-jobs/using-a-matrix-for-your-jobs) The parallel jobs. In use today.
- adopted: [actions/cache](https://github.com/actions/cache) Results for unchanged inputs are reused from the cache. In use today.
- adapted: [Test impact analysis](https://martinfowler.com/articles/rise-test-impact-analysis.html) Only the tests a change reaches.
- adapted: [Nx `affected`](https://nx.dev/ci/features/affected) The affected-test method.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
