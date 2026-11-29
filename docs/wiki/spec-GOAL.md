# Goals: one change runs unattended from a sentence to main
Principle: 1 Guided

Principle 1, Guided · approved by you on 11-24 · 10 of 14 tools adopted

### Problem

- I have more changes than time to watch them. I want to hand over one sentence and walk away.
- A change stalls at whatever step nobody watched, and afterwards I can't tell what happened or why.

### Where it runs

| Where | What happens there |
|---|---|
| In one worker session | A worker runs the goal's steps, from the freeze to the merge. |
| On GitHub | Its issue, its branch, its pull request and the merge queue hold it. |
| On the board | Its state shows there (GOAL-3). |

### Functional requirements

- **GOAL-1** (Changed) A goal is one change: one GitHub issue and one pull request that closes it. It's done when that pull request merges, and a GitHub ruleset lets main change no other way. Its goal file holds its size, what it touches and its done lines (each "Given … when … then …"), which are frozen at the first commit.
  - *What changed:* Names the GitHub issue, the pull request, the ruleset and the goal file. Says when a goal is done: at its merge. Adds the size. Drops "its release", which a goal takes from its task. That the issue is a problem to fix or a sub-issue of a task is now its first test, and is written in TASK-4 and RLS-3.
- **GOAL-2** (Changed) Every goal runs one list of steps: freeze, plan, build, PR, merge, after the merge. Each step's checks come from one table, by the goal's size. Quick checks run through pre-commit, PR checks in GitHub Actions. The merge goes through GitHub's merge queue on the quick checks and the tests the change reaches; the full test set never blocks it.
  - *What changed:* Says what a merge waits for, in the words of your DEL-27.3: the quick checks and the tests the change reaches, never the full test set. Names pre-commit, GitHub Actions and the merge queue. "Quick checks" and "tests" become checks inside build and PR. "Release" moves to Releases. Adds PR. "No step is skipped" and "every feature, report and the board use this list" move to the tests.
- **GOAL-3** (New) A goal is in exactly one state, held on GitHub. Before its pull request opens, its issue's status on the board, a GitHub Project, says queued, running (with its step), waiting (with what it waits for), parked or stopped (with the reason). Then the pull request says it: open, labelled waiting or parked, in the merge queue, merged or closed.
- **GOAL-4** (Changed) Every step is logged: start, end, minutes, tokens and result. When a step goes wrong (refused, failed, over its time limit or redone), the log says what happened and why, in plain words. The goal's pull request shows the log.
  - *What changed:* Adds the last sentence. The rest is your Reviewed text.
- **GOAL-5** (Changed) Each cause gets one suggested fix, to a tool, a setting or a feature, filed once as a GitHub issue, linked to its step and grouped with the same cause seen again. Every release shows a per-step summary, worst first. A fix is applied only through the normal routes: a bug fix, or your review if it changes a feature.
  - *What changed:* Adds "as a GitHub issue". The rest is your Reviewed text.

### Non-functional requirements

- **GOAL-6** (New, Fast) A goal's lead time, the time by the clock from freeze to merge, stays within the limit for its size. The limit is `2` times the usual lead time of recent goals of that size, and never above the ceiling for that size: `1, 3 and 8 hours` for a small, medium and large goal.
- **GOAL-7** (New, Cheap) A goal's token spend stays within the budget for its size. The budget is `2` times the usual spend of recent goals of that size, and never above the ceiling for that size: `1M, 3M and 6M tokens` for a small, medium and large goal.
- **GOAL-8** (New, Autonomous) A goal reaches main without a question to me, unless it meets a safety class.
- **GOAL-9** (New, Private) Nothing private leaves in a goal's commits, pull request or issues: no private name, path, address or key. Before every commit, pre-commit runs the private-name scan and gitleaks. The scan also checks every text posted to GitHub, and GitHub push protection and GitGuardian check every push and pull request for keys.
- **GOAL-10** (New, Portable) A goal survives a crash or a restart. Its work is kept as git commits on its branch, so it resumes at its last finished step and no committed work is lost.

### Non-goals

- It doesn't decide what to build (Tasks does).
- It doesn't cut releases (Releases does).
- It doesn't define the checks or the sizes (Fast does).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| GOAL-1 | Goals with no issue or no goal file, done lines changed after the freeze, and commits on main from no goal. | 0 | None of the 40 newest goal files names its task or its size, and a goal has no issue of its own. |
| GOAL-2 | Places that name a step outside the list, and merges that waited for the full test set. | 0 | The tool on main runs idea, plan, build, review, qa, ship, pr, release. The quick checks are one hand-written git hook, and pre-commit isn't in the repo yet. A pull request's required checks today are the tests its change reaches and the small set. |
| GOAL-3 | Goals whose record disagrees with what GitHub shows. | 0 | 2 seen on 11-23: one record said done while its PR was open, and one said building while it was parked. |
| GOAL-4 | Steps with no log entry, and wrong steps with no cause. | 0 | The pull request lists each step's result and tokens. It has no start, end or minutes. |
| GOAL-5 | Repeat causes filed more than once; releases without the step summary. | 0 | Not measured yet |
| GOAL-6 | Share of goals that reach main within their size's limit. | At least `9 in 10` | Not measured yet. fast-cut, a large goal, had its budget raised from 240 to 400 working minutes, then waited about 14 hours for answers. |
| GOAL-7 | Share of goals that finish within their size's token budget. | At least `9 in 10` | Not measured by size yet. Recent goals had budgets of 3M to 6M. |
| GOAL-8 | Share of goals merged with no question to me. | At least `9 in 10` | Not measured yet. The PR-tool fix needed four answers from me on 11-23. |
| GOAL-9 | Private names, paths, addresses or keys found in anything a goal pushed or posted. | 0 | 0 found on 11-23. One issue did carry a guard's refusal text. GitGuardian runs on every pull request. pre-commit and gitleaks aren't in the repo, and GitHub's secret scanning and push protection are off. |
| GOAL-10 | Share of interrupted goals that resume with no committed work lost. | 100% | 1 reboot on 11-23: no commits were lost, and one test run was. |

### Tests

| ID | Test |
|---|---|
| GOAL-1 | A goal whose issue is neither a problem to fix nor a sub-issue of a task can't freeze. |
| GOAL-1 | A commit that edits a frozen done line is refused. |
| GOAL-1 | Recording a plan with no size is refused. |
| GOAL-1 | Merging the pull request closes the goal's issue and shows the goal as done. |
| GOAL-1 | A direct push to main is refused by the ruleset. |
| GOAL-2 | A feature page, a report or the board naming a step not on the list fails the docs check. |
| GOAL-2 | A goal that skips a step can't merge. |
| GOAL-2 | A pull request with its quick checks and reached tests green enters the merge queue while the full test set is red or still running. |
| GOAL-2 | A red full test run on main opens one issue and blocks no pull request. |
| GOAL-2 | The step drawing is generated from the code, and a step added to the code but not to this list fails the docs check. |
| GOAL-2 | After a merge, the machine's copy of main updates by itself, and the next goal runs on the new tools. |
| GOAL-3 | A goal whose pull request is open or queued never shows merged or done. |
| GOAL-3 | Parking a goal shows it as parked on the board, with when and why. |
| GOAL-3 | A goal that waits for my answer after its pull request opens carries the waiting label, and the board shows it as waiting. |
| GOAL-3 | Closing a goal's pull request on GitHub shows the goal as closed on the board. |
| GOAL-4 | After a toy goal merges, its log has one entry per step; a step refused twice shows both refusals quoted with a cause. |
| GOAL-4 | The pull request's description lists every step with its minutes, tokens and result, and it's updated when the goal merges. |
| GOAL-5 | Two goals hitting the same refusal produce one GitHub issue with both linked; the release's notes list each step's time and failures. |
| GOAL-6 | A toy goal past its size's limit shows as late on the board, with its cause. |
| GOAL-6 | With fewer than `20` finished goals of a size, the ceiling is the limit. |
| GOAL-6 | When `2` times the usual is above the ceiling, the limit stays at the ceiling. |
| GOAL-6 | Changing the factor in the settings file changes every limit on the next run, with no code change. |
| GOAL-7 | A toy goal that passes its budget shows the overrun and both figures in its log. |
| GOAL-7 | With fewer than `20` finished goals of a size, the ceiling is the budget. |
| GOAL-8 | A toy goal with three process breaks merges with no question asked, and its release issue lists all three. |
| GOAL-9 | A commit with a planted private name is refused by the pre-commit hook. |
| GOAL-9 | A commit with a planted key is refused by gitleaks. |
| GOAL-9 | An issue body with a planted private name is refused before it's posted. |
| GOAL-9 | Health fails while GitHub secret scanning or push protection is off on the repo. |
| GOAL-9 | A pull request with a planted key fails its GitGuardian check. |
| GOAL-10 | Kill a toy goal mid-build; after a restart it resumes at its last finished step. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `usual_window` | 20 | "The usual" for a size is the middle value of this many recent finished goals of that size. |
| `limit_factor` | 2 | A time limit or a token budget is the usual times this. |
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `goal_time_ceiling` | 1, 3 and 8 hours | The most a small, medium and large goal's time limit can be. It applies alone until enough goals have run. |
| `goal_token_ceiling` | 1M, 3M and 6M tokens | The most a small, medium and large goal's token budget can be. It applies alone until enough goals have run. |

### Reference

- adopted: [GitHub pull requests](https://docs.github.com/en/pull-requests) A goal is delivered as one pull request.
- adopted: [GitHub Actions](https://docs.github.com/en/actions) The pull request's checks run as jobs.
- adopted: [GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) Merges go through the queue, on required checks.
- adopted: [GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) Main changes only through a merge.
- adopted: [GitHub issues and sub-issues](https://docs.github.com/en/issues) A goal's issue asks for the change, and each cause is filed once as an issue.
- adopted: [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects) The board that holds each goal's state before its pull request opens.
- adopted: [pre-commit](https://pre-commit.com/) Quick checks and the private-name scan run as hooks. DEL-25 names it, and it isn't in the repo yet.
- adopted: [GitGuardian](https://www.gitguardian.com/) Checks every pull request for keys.
- adopted: [gitleaks](https://github.com/gitleaks/gitleaks) Checks every commit for keys. DEL-9 names it, and it isn't in the repo yet.
- adopted: [GitHub secret scanning and push protection](https://docs.github.com/en/code-security/secret-scanning) Refuses a push that holds a key. DEL-9 names it, and it's off on this repo.
- adapted: [Gherkin: Given, When, Then](https://cucumber.io/docs/gherkin/reference/) The form of a done line.
- adapted: [DORA: lead time for changes](https://dora.dev/guides/dora-metrics-four-keys/) The measure behind a goal's lead time, counted here from freeze to merge.
- adapted: [Trunk-based development](https://trunkbaseddevelopment.com/) Small changes, merged often to one main branch.
- adapted: [Google SRE: blameless postmortems](https://sre.google/sre-book/postmortem-culture/) Every failed step records its cause.

### Revisions

- Draft 6, 2026-11-24: every feature says where it runs.
- Draft 5, 2026-11-24: main as staging, and a production branch that only a release changes.
- Draft 4, 2026-11-24: your five adoptions written in.
- Draft 3, 2026-11-23: your two rules applied, numbers as settings and tools named.
- Draft 2, 2026-11-23: written by operation-top from your review.

---
