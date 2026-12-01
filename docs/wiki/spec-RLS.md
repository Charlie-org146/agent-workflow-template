# Releases: a brief I approve, cut only when it's whole
Principle: 1 Guided

Principle 1, Guided · approved by you on 11-24 · 6 of 9 tools adopted

### Problem

- I need a release to mean one thing: the tasks I picked, all merged, green, with everything owed settled.
- Today every merge is a release, so there's no line between what's being built and what's in use.

### Where it runs

| Where | What happens there |
|---|---|
| On GitHub | A release is a milestone with a brief page, then a tag and a GitHub Release. |
| In GitHub Actions | The release workflow cuts it and moves production. |
| In the operation session | The loop closes the milestone when the release is whole. |

### Functional requirements

- **RLS-1** (Reviewed) Three kinds of release, each with one job. A major is a clean-up (no open issues, an empty known-red list, health green). A minor adds what its brief names. A patch fixes bugs only. Version numbers follow the kind.
- **RLS-2** (Changed) Before a major or minor, I approve a release brief: what it's about and what "done" means. The brief is a page in the repo, approved like a requirement. The release is one GitHub milestone, named by its version, that holds its tasks and its due date. A change to the brief is a pull request I approve.
  - *What changed:* The brief is a page I approve as a GitHub review, not a frozen file that gets replaced. The release is a GitHub milestone, which lists its tasks by itself. The record of what shipped moves to the GitHub Release (RLS-4).
- **RLS-3** (Changed) A release contains exactly the task issues in its milestone. A task that adds a feature merges to main only once it is in a milestone whose brief I've approved. A fix, a goal whose issue is a problem to fix, merges at any time and ships in the next release, or sooner as a patch cherry-picked onto production.
  - *What changed:* Membership is the task issue's milestone, not a frozen list in the brief. Says what a fix is. A fix ships in the next release, or sooner as a patch cherry-picked onto production, which is new with the production branch.
- **RLS-4** (Changed) Main is staging, and the production branch holds only what's released, as in GitLab Flow. Only a cut changes production: a workflow in GitHub Actions merges main into it, tags the result by Semantic Versioning and publishes a GitHub Release. A goal's merge never cuts a release. Adopting repos run only production, and the template's own loop runs main.
  - *What changed:* New with your staging and production idea. Main becomes the staging branch, and a production branch holds only releases, following GitLab Flow. A cut is the only thing that changes production, and it also tags and publishes. Other repos run production, and the template's own loop runs main, as you chose on 11-24.
- **RLS-5** (New) The loop cuts a major or minor by closing its milestone once its tasks are done, and a patch when fixes have merged. Every cut needs the full test set green on its commit and no known-red entry a branch added. A minor also needs its deliver-first issue settled; a major, its clean-up and my approval in a GitHub environment.

### Non-functional requirements

- **RLS-6** (New, Fast) A release is cut within `10 minutes` of becoming whole: its last task done and its gate green.
- **RLS-7** (New, Sensed) A release's ETA is its milestone's due date, and it's a commitment: at least `9 in 10` minors are cut by their first due date. A passed one shows as missed, with its cause and a new date.

### Non-goals

- It doesn't write the spec (Principles and Features do).
- It doesn't run goals or tasks (Goals and Tasks do).
- It never deletes or rewrites a published release. A bad one is followed by a new patch that reverts it, on my word.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| RLS-1 | Releases whose content doesn't match their kind. | 0 | At least 1: v1.0.168, a patch, shipped a feature. Main has 169 patch tags. |
| RLS-2 | Majors and minors whose milestone has no brief I approved, plus brief changes with no approving review. | 0 | The v1.1.0 brief has been replaced at least twice, and adding three tasks needed a goal. The v1.1.0 milestone exists, with 27 open issues. |
| RLS-3 | Feature changes on main from a task in no approved milestone, plus changes on production that aren't on main. | 0 | Not measured yet |
| RLS-4 | Changes to production made by anything but a cut, plus adopting repos running something that isn't on production. | 0 | There is one branch, main, and each merge to it has cut a patch release, 169 so far. |
| RLS-5 | Releases cut with the full test set red or not run, a branch's known-red entry left, or an open deliver-first line. | 0 | Main is red on 3 tests, and it carries 2 known-red entries that a branch added. |
| RLS-6 | Share of releases cut within the cut limit of becoming whole. | 100% | Not measured yet |
| RLS-7 | Share of minors cut by their first due date. | At least `9 in 10` | The v1.1.0 milestone has no due date: its cut is "not estimated". |

### Tests

| ID | Test |
|---|---|
| RLS-1 | Cutting a patch that adds a feature is refused. |
| RLS-1 | A release never takes a version that already exists as a tag: it picks the next version after the newest of VERSION and the existing tags, and a tag that appears during the release (a race) still refuses it. |
| RLS-2 | A milestone for a minor with no approved brief page starts no task. |
| RLS-2 | A task issue put in the milestone shows on the milestone's page with no edit to the brief. |
| RLS-2 | A pull request that changes a brief can't merge without my approving review. |
| RLS-3 | A feature task in no milestone builds green but can't merge. Once I put it in an approved milestone, it merges. |
| RLS-3 | A fix merges to main with no milestone. |
| RLS-3 | A fix whose diff changes Reviewed text is refused as a fix. |
| RLS-3 | With an unreleased feature on main, a fix already on main is cherry-picked onto production and cut as a patch. |
| RLS-3 | A change that isn't on main is never cherry-picked onto production. |
| RLS-3 | The loop moving an approved task to another milestone is refused. |
| RLS-4 | Merging a goal changes main and creates no tag. |
| RLS-4 | A push to production from anything but the release workflow is refused by its ruleset. |
| RLS-4 | After a cut, production, the new tag and the GitHub Release all point at the same commit. |
| RLS-4 | The GitHub Release lists every task in it, with its merged pull requests. |
| RLS-4 | An adopting repo installs only a version that is on production. |
| RLS-4 | The template's own loop runs its tools from `main`, and changing that one setting to production puts it on the last release. |
| RLS-5 | Closing a milestone with one task still running cuts nothing, and the milestone reopens with the reason. |
| RLS-5 | Cutting any release while the full test set is red, or hasn't run on that commit, is refused. |
| RLS-5 | Cutting a release while a known-red entry added by a branch remains is refused. |
| RLS-5 | Cutting a minor with an open deliver-first line is refused, and I get the one list. |
| RLS-5 | A major's release job waits in its GitHub environment until I approve it. |
| RLS-6 | A toy release whose last task merges with a green gate is tagged within `10 minutes`. |
| RLS-7 | A toy release past its due date shows as missed, with its cause and a new date. |
| RLS-7 | Moving a milestone's due date later keeps the first date on record. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `release_cut_limit` | 10 minutes | A release is cut within this of becoming whole. |
| `run_from` | main | The branch this repo's loop runs its tools from: main here, production in an adopting repo. |

### Reference

- adopted: [Semantic Versioning 2.0.0](https://semver.org/) The version number of each cut.
- adopted: [GitHub milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones) A release is one milestone: its version, its due date and its tasks.
- adopted: [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) Each cut publishes one, with its notes generated.
- adopted: [GitHub Actions](https://docs.github.com/en/actions) The release workflow, and the full test set at the cut.
- adopted: [GitHub environments with required reviewers](https://docs.github.com/en/actions/deployment/targeting-different-environments/using-environments-for-deployment) My approval of a major.
- adopted: [GitLab Flow: a production branch, with fixes upstream first](https://about.gitlab.com/topics/version-control/what-is-gitlab-flow/) Main is staging, production holds what's released, and a fix lands on main before it's cherry-picked.
- adapted: [Shape Up: the betting table](https://basecamp.com/shapeup) Pick the work for a cycle up front.
- adapted: [PEP 602](https://peps.python.org/pep-0602/) After the freeze only fixes go in.
- adapted: [Trunk-based development: branch for release](https://trunkbaseddevelopment.com/branch-for-release/) Fixes are made on the trunk and cherry-picked to the released line.

### Revisions

- Draft 6, 2026-11-24: every feature says where it runs.
- Draft 5, 2026-11-24: main as staging, and a production branch that only a release changes.
- Draft 4, 2026-11-24: your five adoptions written in.
- Draft 3, 2026-11-23: your two rules applied, numbers as settings and tools named.
- Draft 2, 2026-11-23: written by operation-top from your review.

---
