# Guards: main, production and the guards themselves can't be bypassed
Principle: 6 Private and guarded

Principle 6, Private and guarded · approved by you on 11-24 · 5 of 5 tools adopted, 2 in use today

*What it is:* Settings on GitHub, checked by health.

### Problem

- A guard that can be skipped with one flag isn't a guard.
- There is no code owners file, and GitHub's own secret scanning and push protection are off on this repo.

### Where it runs

| Where | What happens there |
|---|---|
| On every push and merge | A GitHub ruleset refuses what isn't allowed on main and on production. |
| On every pull request that touches a guard | GitHub asks for my review, as code owner. |
| In health, on the schedule | Health reads each guard and fails when one is off. |

### Functional requirements

- **GUARD-1** (New) A GitHub ruleset refuses direct pushes, force pushes and deletion on main and on production. Merges to main go only through the merge queue, and only the release workflow changes production. No one has a bypass.
- **GUARD-2** (New) I'm the code owner of the guards: the workflows, the hooks' settings and the code owners file. A pull request that changes one merges only after I approve it.
- **GUARD-3** (New) A commit that skips the hooks is caught: the same checks run again in GitHub Actions on the pull request, and the skip is flagged.

### Non-functional requirements

- **GUARD-4** (New, Sensed) Health reads every guard every `4 hours` and fails when one is off: the rulesets, secret scanning, push protection, the code owners file and the app's access. The OpenSSF Scorecard action scores them.

### Non-goals

- It doesn't scan for private names or keys (Private-name scan and GOAL-9 do).
- It doesn't limit what the loop's app can reach (Least access does).
- It never changes a ruleset itself. Rulesets are mine to set.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| GUARD-1 | Bypass actors on a ruleset, plus changes that reached main or production another way. | 0 | The Main ruleset is active with no bypass actor. There is no production branch. |
| GUARD-2 | Changes to a guard merged without my approving review. | 0 | There is no code owners file. |
| GUARD-3 | Commits on main that skipped the hooks. | 0 | Not measured yet. |
| GUARD-4 | Guards found off. | 0 | Secret scanning and push protection are off, and there is no code owners file. |

### Tests

| ID | Test |
|---|---|
| GUARD-1 | A force push to main is refused. |
| GUARD-1 | A push to production from anything but the release workflow is refused. |
| GUARD-1 | Adding a bypass actor to a ruleset fails health. |
| GUARD-2 | A pull request that changes a workflow needs my approving review. |
| GUARD-2 | A pull request that changes the hooks' settings needs my approving review. |
| GUARD-3 | A commit made with the hooks skipped fails its pull request's checks and is flagged. |
| GUARD-4 | Turning push protection off turns health red at its next run. |
| GUARD-4 | A drop in the Scorecard score opens one finding. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `full_run_every` | 4 hours | How often health and the full test set run. |

### Reference

- adopted: [GitHub rulesets with merge queue and required checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) Main and production can't be pushed to, forced or deleted. In use today.
- adopted: [GitHub code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) I own the guards, so a change to one needs my approval. Not in use yet.
- adopted: [GitHub Actions](https://docs.github.com/en/actions) Runs the quick checks again on the pull request. In use today.
- adopted: [GitHub secret scanning and push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection) Refuses a push that holds a key. Not in use yet.
- adopted: [OpenSSF Scorecard](https://github.com/ossf/scorecard) Scores the repo's guards. Not in use yet.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
