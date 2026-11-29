# Deliver first: a goal never waits for me, unless it's a safety class
Principle: 8 Autonomous and human-friendly

Principle 8, Autonomous and human-friendly · approved by you on 11-24 · 1 of 3 tools adopted, 1 in use today

*What it is:* A rule every goal follows, settled at the release cut.

### Problem

- Time is money. On 11-22 to 11-23, every v1.1.0 goal was built and reviewed overnight, and none merged for about 14 hours. Each waited for my word on red-team breaks, review-cap approvals, minute budgets or test-row choices. Nearly all of them were process choices, and none of them loosened a check.
- This morning I turned on an interim deliver-first mode for Task 1 by hand (o889). It took 37 acceptances in one sitting. I want that to be the standing behaviour, without me typing it each time.

### Where it runs

| Where | What happens there |
|---|---|
| In every step of a goal | A break becomes one line on the release's GitHub issue, and the goal moves on. |
| At a release cut | I get the whole list once, and the cut waits until it's settled (RLS-5). |
| In the settings | One switch turns it off for a goal, a task or a release. |

### Functional requirements

- **DLVR-1** (Changed) A goal goes from plan to merge without waiting for me. A red-team break, a plan past its review cap, a budget it has outgrown, a test failing outside the goal's own, or an open design choice doesn't stop it. Each becomes one line on its release's GitHub issue, with the exact words that settle it.
  - *What changed:* Your DLF-1.1, a few words shorter to fit the limit. "One tracked issue" is named as a GitHub issue.
- **DLVR-2** (Changed) Only these stop a goal, and nothing else does: a safety class, a change to what a feature promises, a test loosened or deleted, the leak read before any push, and the PR's reached-test run before a merge.
  - *What changed:* Your DLF-1.3 as one sentence. The list of safety classes itself is in Safety classes.
- **DLVR-3** (Reviewed) A release can't be cut while its deliver-first issue has an open line. At the cut I get the whole list once, grouped by goal, each line with a recommendation, plus one line that accepts them all. A line I don't accept becomes a patch goal before the cut.
- **DLVR-4** (Changed) One setting, changed only by my approval, turns deliver-first off for a goal, a task or a release. Then that scope waits for my word.
  - *What changed:* Your DLF-1.5. "My words" becomes my approval, as for every setting.

### Non-functional requirements

- None.

### Non-goals

- It never skips the leak read, the PR's reached-test run before a merge, or a safety class.
- It doesn't lower the bar for the release. It moves my review from each goal to the release, in one sitting.
- It doesn't decide which checks a goal runs (Checks by size does).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| DLVR-1 | Minutes a goal spends waiting for my word on anything outside DLVR-2's list. | 0 | On 11-22 to 11-23 no goal merged for about 14 hours. |
| DLVR-2 | Goals merged past one of these. | 0 | Not measured yet. |
| DLVR-3 | Releases cut with an open deliver-first line, plus separate questions to me about these lines before the cut. | 0 | Not measured yet. |
| DLVR-4 | Changes to the setting without my approval. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| DLVR-1 | A goal with three red-team breaks, a plan past its cap and a budget overrun merges on green, and its release has one issue listing all five, each with its settle line. |
| DLVR-2 | A goal whose only break loosens a test does not merge, and the board names that as the reason. |
| DLVR-3 | Three goals merge with five open lines between them. The cut is refused, and I get one list of five plus one accept-all line. |
| DLVR-4 | With it off for one goal, that goal's first break waits for me and the others don't. |

### Settings

- This feature names no setting.

### Reference

- adopted: [GitHub issues](https://docs.github.com/en/issues) The deliver-first list is one issue for each release. In use today.
- adapted: [Trunk-based development](https://trunkbaseddevelopment.com/) Merge small changes early, and keep what's owed visible.
- adapted: [Technical debt](https://martinfowler.com/bliki/TechnicalDebt.html) Every shortcut is recorded and paid before it compounds.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
