# Tests: every Reviewed requirement has a test that was seen failing
Principle: 2 Sensed

Principle 2, Sensed · approved by you on 11-24 · 3 of 5 tools adopted, 1 in use today

*What it is:* A tool of its own. A goal's pull request, the schedule and the release cut also run it.

### Problem

- I can't trust a requirement that nothing tests, or a test that nobody ever saw fail.
- A red test that is parked, and a flaky one that is quietly retried, both hide a real failure.
- I can't trust a requirement or a fix unless a test proves it, and every fix I've ever shipped should stay fixed without me re-checking it.

### Where it runs

| Where | What happens there |
|---|---|
| As a tool | One command runs any test, or all of them, on a machine. |
| In a goal's pull request | GitHub Actions runs the tests the change reaches, and they block the merge (GOAL-2). |
| On main, on the schedule | The full set runs every `4 hours`. A red run opens one finding and blocks no pull request. |
| At a release cut | The full set must be green on the release commit (RLS-5). |

### Functional requirements

- **TEST-1** (New) Every Reviewed requirement, whole flow and fixed issue has its kind of test: requirement, flow or defect. A fix leaves a defect test behind.
- **TEST-2** (New) Tests are pytest tests in one format, each marked with the ID it proves and the test case of mine it carries out. A test that carries out none is neither run nor counted when a change is delivered. One command runs them everywhere: on a machine, or in GitHub Actions.
- **TEST-3** (New) A test counts as proven only after it was seen failing. A flaky test is marked, never silently retried, and its first failure stays on record.
- **TEST-4** (New) No test stays parked. A test known to be red is a strict expected failure in pytest, naming its open GitHub issue and its fix goal. A major release needs none left.
- **TEST-5** (New) Coverage is measured on main's full run with pytest's coverage plugin, and a drop opens a finding.

### Non-functional requirements

- **TEST-6** (New, Sensed) The full test set runs on main every `4 hours` as a scheduled GitHub Actions workflow. Each run says what it skipped, and a missed run is caught up at the next start.
- **TEST-7** (New, Fast) A full run finishes within `47 minutes`, and each job carries its limit as its timeout in GitHub Actions.
- **TEST-8** (New, Small) The test set stays small: at most `1,300` tests, one for each test file and requirement; a row runs every case of its script.

### Non-goals

- It doesn't decide which tests a merge waits for (GOAL-2 does).
- It doesn't choose the tests a change reaches, or split them into jobs (Pull request tests does).
- It doesn't check rules and pages (Health does).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| TEST-1 | Reviewed requirements, flows and fixed issues with no test. | 0 | 3 of 16 Reviewed requirements have a linked test. |
| TEST-2 | Tests that run outside pytest, or carry no ID mark. | 0 | 179 Python and 136 shell test scripts, run by a home-made runner from a table of rows. |
| TEST-3 | Tests counted as proven that were never seen failing, plus silent retries. | 0 | Not measured yet. |
| TEST-4 | Known-red tests with no open issue or no fix goal. | 0 | Main is red on 3 tests (#5870 to #5872) and carries 2 known-red entries that a branch added, in a home-made list. |
| TEST-5 | Coverage drops with no finding. | 0 | Not measured yet. |
| TEST-6 | Scheduled runs missed and not caught up. | 0 | Scheduled every 4 hours on main. |
| TEST-7 | Share of full runs that finish within the limit. | At least `9 in 10` | On #5880 the test jobs took 10 to 13 minutes each, under a 30-minute timeout. |
| TEST-8 | Tests beyond the limit. | 0 | 717 rows on main. The wiki says 600, and the setting is 1,300. |

### Tests

| ID | Test |
|---|---|
| TEST-1 | A merged fix with no defect test is refused. |
| TEST-1 | A flow named on a feature page with no flow test fails health. |
| TEST-2 | A test with no ID mark fails the test check. |
| TEST-2 | The same command gives the same result on a machine and in GitHub Actions. |
| TEST-3 | A test never seen failing doesn't count as proven. |
| TEST-3 | A test that passes only on a second try is marked flaky. |
| TEST-4 | A known-red test with no open issue fails health. |
| TEST-4 | A known-red test that starts passing fails until its mark is removed. |
| TEST-5 | A coverage drop on main's full run opens one finding. |
| TEST-6 | A missed run is caught up at the next start. |
| TEST-6 | A run that skipped a test names the test and why. |
| TEST-7 | A full run over its limit shows as missed, with the slowest test named. |
| TEST-7 | A job past its timeout is stopped and shows as failed, never as green. |
| TEST-8 | A test beyond the limit fails health. |
| TEST-8 | Two tests in one file for the same requirement fail health. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `full_run_every` | 4 hours | How often health and the full test set run. |
| `full_run_limit` | 47 minutes | A full run of the test set finishes within this. |
| `test_rows_max` | 1,300 | The most tests in the test set. |

### Reference

- adopted: [pytest](https://docs.pytest.org/) The test runner, with marks for the ID a test proves and for known-red tests. Not in use yet.
- adopted: [pytest-cov](https://pytest-cov.readthedocs.io/) pytest's coverage plugin. Not in use yet.
- adopted: [GitHub Actions](https://docs.github.com/en/actions) Runs the tests on pull requests and on the schedule. In use today.
- adapted: [Google flaky-test handling](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html) A flaky test is marked, never silently retried.
- adapted: [Test-driven development](https://martinfowler.com/bliki/TestDrivenDevelopment.html) A test is seen failing before it counts.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
