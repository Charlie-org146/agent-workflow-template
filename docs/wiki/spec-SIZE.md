# Checks by size: the loop sizes each goal, and one table says which checks it runs
Principle: 3 Fast

Principle 3, Fast · approved by you on 11-24 · 1 of 3 tools adopted, 1 in use today

*What it is:* A rule every goal follows, read from the settings.

### Problem

- Every one of my goals runs the full set of checks, whether it's a 20-line fix or a new gate. On 11-22 to 11-23, plan review took 32 to 144 minutes a goal, whatever its size.
- Today a goal's size and its checks are argued over in messages, and they often wait for my word.

### Where it runs

| Where | What happens there |
|---|---|
| At a goal's freeze | The loop sizes the goal from its plan and labels its GitHub issue. |
| In every step of a goal | The step runs the checks in its size's row, in the form the row names. |
| At the end of a goal's build | A goal that grew past its size is sized up, and the added checks run. |
| At a release cut | The release lists every check a goal skipped or ran light. |

### Functional requirements

- **SIZE-1** (Changed) The loop sizes each goal at the freeze from its plan. Small is at most `3 files and 150 lines` with no gate; medium is at most `10 files`; anything else, and any goal touching a safety class, is large. A label on the goal's GitHub issue shows the size. It only goes up during a goal, and I can change it.
  - *What changed:* Your ASZ-1.1 to ASZ-1.3 in one statement, with the size lines moved to settings. Adds that the size shows as a label on the goal's GitHub issue.
- **SIZE-2** (Changed) One settings table lists, for small, medium and large goals, which checks run and in which named form, from the plan's reviews to the PR's tests. The template ships defaults, and a change to the table is a pull request I approve.
  - *What changed:* Your CBS-1.1. "Only my words change the table" becomes a pull request I approve. The table also says how deep the plan goes, which was DEL-22's plan level, so a goal has one size.
- **SIZE-3** (Reviewed) Some checks are in every row and can't be lightened: the build gate, the PR's reached-test run before merge, two leak readers on hand-written text before any push, and every safety class.
- **SIZE-4** (Reviewed) Each lighter form is defined in advance and says what it still covers, such as one review round, or one red-team pass with no reruns. A goal never improvises a lighter check.
- **SIZE-5** (Reviewed) Each check names the later check that covers the same risk. When that later check is certain to run on the same change, the earlier one is skipped, and the record names the cover. One example: the local test run, when the PR's reached-test run on GitHub is the merge evidence.

### Non-functional requirements

- **SIZE-6** (Reviewed, Sensed) Every check a goal skipped or ran light is listed on its release. The cut shows the list and can require a full run of any of them first.

### Non-goals

- It doesn't make any check faster or cheaper (Quick checks, Pull request tests and Cheapest means do).
- It never sizes a safety-class goal below large.
- It never skips a check on the fixed list.
- It doesn't say what a merge waits for (GOAL-2 does).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| SIZE-1 | Goals with no recorded size and reason, plus goals waiting for my word on their size or checks. | 0 | No goal on main has a recorded size. |
| SIZE-2 | Checks run that the table doesn't call for. | 0 | Every goal runs the full set of checks, whatever its size. |
| SIZE-3 | Goals merged without one of these. | 0 | Not measured yet. |
| SIZE-4 | Lighter checks recorded without a named form. | 0 | Not measured yet. |
| SIZE-5 | Checks run whose risk a later check on the same change fully covers. | 0 | fast-cut ran 3 local test runs and 2 page regenerations before its PR, and the PR then ran the tests again. |
| SIZE-6 | Skipped or light checks missing from the release list. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| SIZE-1 | A new goal inside the small line with no gate is sized small with its reason, and its checks start without a question to me. |
| SIZE-1 | A small goal whose diff passes the small line is re-sized, and the added checks run before its PR. |
| SIZE-1 | A goal that touches a safety class is sized large. |
| SIZE-1 | My line sizes a goal up; the board shows the new size with my words. |
| SIZE-2 | A small goal's record shows exactly the table's checks for small, each in its named form. |
| SIZE-2 | A pull request that changes the table needs my approving review. |
| SIZE-3 | A table row that skips the PR's reached-test run for small goals is refused when settings are read. |
| SIZE-4 | A medium goal's red team runs light; its record names the form and shows one pass. |
| SIZE-5 | A goal whose PR gets a reached-test run on GitHub records no local test run, and names that run as the cover. |
| SIZE-6 | Three goals skip a check; the release lists all three, and a cut that requires it runs it first. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `size_small` | 3 files and 150 lines | A goal at or under this, with no gate and no safety class, is small. |
| `size_medium` | 10 files | A goal at or under this, with no safety class, is medium. |

### Reference

- adopted: [GitHub issues and labels](https://docs.github.com/en/issues) A goal's size shows as a label on its issue. In use today.
- adapted: [Google: test sizes](https://testing.googleblog.com/2010/12/test-sizes.html) Small, medium and large, each with its own checks.
- adapted: [Test impact analysis](https://martinfowler.com/articles/rise-test-impact-analysis.html) Depth of checking follows what the change can reach.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
