# Quick checks: lint, docs, names and sizes before every push
Principle: 3 Fast

Principle 3, Fast · approved by you on 11-24 · 3 of 4 tools adopted, 0 in use today

*What it is:* Part of a goal's build step. Also a tool: one command runs them.

### Problem

- Each goal ran three 15-minute test lanes on the Mac, one goal at a time, and queued for hours behind the single slot.
- No linter runs in the repo, so a slip in a script is found by a test minutes later, or not at all.

### Where it runs

| Where | What happens there |
|---|---|
| In a goal's build step | pre-commit runs them before every commit and every push. |
| As a tool | One command runs them on any change. |
| In a goal's pull request | The same checks run once more in GitHub Actions, so a skipped hook can't hide (Guards). |

### Functional requirements

- **QUICK-1** (Reviewed) Quick checks run before every push through the standard pre-commit framework: lint, the docs check, the private-name scan and the size limits.
- **QUICK-2** (New) Lint is Ruff for the Python scripts and ShellCheck for the shell scripts, each run as a pre-commit hook.
- **QUICK-3** (Changed) No full test lane runs on the machine. Tests run on GitHub, the full set on main (Pull request tests). A machine runs a lane only when GitHub is unavailable.
  - *What changed:* Your DEL-25.3. The pointer "DEL-26" is now the feature's name.
- **QUICK-5** (New) A machine runs only the tests GitHub can't run: the rows in the skips list that the change reaches, before the pull request, and all of them on the main commit before its promotion. A pull request's GitHub run runs only the rows the change reaches at L0 and L1 (not L2); every other test, L2 included, is proven by the full GitHub run on that exact commit, before the promotion to production.
  - *What changed:* QUICK-3's text and QUICK-5 are the owner's yes-93 answer (o1186, staging-feature-changes-draft-2026-11-28.md, sha 13c74ff1).
  - *What changed:* the pull request's GitHub run runs only the rows the change reaches at L0 and L1 (task 23, v110-pr-reached-rows-3; owner item 145).

### Non-functional requirements

- **QUICK-4** (Changed, Fast) The quick checks finish within `1 minute`.
  - *What changed:* Your DEL-25.2, with the number moved to a setting.

### Non-goals

- It doesn't run tests (Pull request tests does).
- It doesn't decide the size limits or the private names (Size limits and Private-name scan do). It runs them.
- It never rewrites a file at pull request time: generated parts aren't committed (FEAT-1).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| QUICK-1 | Pushes that skipped the quick checks. | 0 | pre-commit isn't in the repo. One hand-written git hook runs the private-name scan. |
| QUICK-2 | Scripts on main with a lint error. | 0 | No linter runs in the repo. |
| QUICK-3 | Local full lanes while GitHub was available. | 0 | On 11-23 goals still ran local lanes: fast-cut ran three. |
| QUICK-4 | Quick-check runs over their limit. | 0 | Not measured yet. |
| QUICK-5 | Rows run on the machine that GitHub can run, while GitHub is available. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| QUICK-1 | A push with a private word or an over-size file is refused before it leaves the machine. |
| QUICK-2 | A Python script with an unused import fails Ruff. |
| QUICK-2 | A shell script with an unquoted variable fails ShellCheck. |
| QUICK-3 | With GitHub available, a goal reaches its PR without a local lane. |
| QUICK-4 | The quick checks on a typical goal finish within the limit. |
| QUICK-5 | Given a change that reaches one GitHub-runnable row and one skips-list row, when the goal's test step runs, then only the skips-list row runs on the machine, and the merge waits for the full GitHub run on the exact head. |
| QUICK-5 | Given GitHub is unavailable, when the test step runs, then the old local lane runs and the record says why. |
| QUICK-5 | Given a change that reaches one L0 row, one L1 row and one L2 row, when its pull request runs, then the L0 and L1 rows run and the L2 row does not; the L2 row is proven by the full GitHub run on the exact commit before the promotion. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `quick_check_limit` | 1 minute | The quick checks finish within this. |

### Reference

- adopted: [pre-commit](https://pre-commit.com/) Runs the quick checks before every push. Not in use yet.
- adopted: [Ruff](https://docs.astral.sh/ruff/) Lint for the Python scripts. Not in use yet.
- adopted: [ShellCheck](https://www.shellcheck.net/) Lint for the shell scripts. Not in use yet.
- adapted: [Trunk-based development](https://trunkbaseddevelopment.com/) Small changes, checked fast.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
