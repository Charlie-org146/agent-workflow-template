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
- **TEST-4** (New) No test stays parked. A test known to be red is a strict expected failure in pytest, naming its open GitHub issue and its fix goal. A major release needs none left. *Set aside 2026-12-09: no check runs this since my two test points.*
- **TEST-5** (New) Coverage is measured on main's full run with pytest's coverage plugin, and a drop opens a finding. *Set aside 2026-12-09: no check runs this since my two test points.*

### Non-functional requirements

- **TEST-6** (Changed, Sensed) My daily cases run on main once a day as a scheduled GitHub Actions workflow. A result older than 48 hours counts as none.
- **TEST-7** (New, Fast) A full run finishes within `47 minutes`, and each job carries its limit as its timeout in GitHub Actions. *Set aside 2026-12-09: no check runs this since my two test points.*
- **TEST-8** (New, Small) The test set stays small: at most `1,300` tests, one for each test file and requirement; a row runs every case of its script. *Set aside 2026-12-09: no check runs this since my two test points.*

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
| TEST-4 | Known-red tests with no open issue or no fix goal. (set aside 2026-12-09) | 0 | Main is red on 3 tests (#5870 to #5872) and carries 2 known-red entries that a branch added, in a home-made list. |
| TEST-5 | Coverage drops with no finding. (set aside 2026-12-09) | 0 | Not measured yet. |
| TEST-6 | Daily runs missed. | 0 | Scheduled every 4 hours on main. |
| TEST-7 | Share of full runs that finish within the limit. (set aside 2026-12-09) | At least `9 in 10` | On #5880 the test jobs took 10 to 13 minutes each, under a 30-minute timeout. |
| TEST-8 | Tests beyond the limit. (set aside 2026-12-09) | 0 | 717 rows on main. The wiki says 600, and the setting is 1,300. |

### Tests

| ID | Test | Checked on |
|---|---|---|
| TEST-2 | **TEST-2 case 1** (an unmarked test isn't run)<br>Given: a test marked with no test case of mine<br>When: before merge<br>Then: when a change is delivered, the test is neither run nor counted in the result<br>Checked by: script<br>Blocking: yes | |
| TEST-2 | **TEST-2 case 2** (the mark must point at a real case)<br>Given: a test marked with a test case that doesn't exist on any page<br>When: before merge<br>Then: when the docs check runs, it fails and names the test<br>Checked by: script<br>Blocking: yes | |
| TEST-2 | **TEST-2 case 3** (one command everywhere)<br>Given: a test marked with a test case of mine<br>When: before merge<br>Then: when the before-merge run and the daily run on main both run it, both runs give that test the same result<br>Checked by: script<br>Blocking: yes | |
| TEST-6 | **TEST-6 case 1** (a stale daily result counts as none)<br>Given: a daily case whose latest daily run on main is more than 48 hours old<br>When: before merge<br>Then: when the case status report is shown, that case has no result<br>Checked by: script<br>Blocking: yes | |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `full_run_every` | 4 hours | How often health and the full test set run. (set aside 2026-12-09) |
| `full_run_limit` | 47 minutes | A full run of the test set finishes within this. (set aside 2026-12-09) |
| `test_rows_max` | 1,300 | The most tests in the test set. (set aside 2026-12-09) |

### Reference

- adopted: [pytest](https://docs.pytest.org/) The test runner, with marks for the ID a test proves and for known-red tests. Not in use yet.
- adopted: [pytest-cov](https://pytest-cov.readthedocs.io/) pytest's coverage plugin. Not in use yet.
- adopted: [GitHub Actions](https://docs.github.com/en/actions) Runs the tests on pull requests and on the schedule. In use today.
- adapted: [Google flaky-test handling](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html) A flaky test is marked, never silently retried.
- adapted: [Test-driven development](https://martinfowler.com/bliki/TestDrivenDevelopment.html) A test is seen failing before it counts.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
