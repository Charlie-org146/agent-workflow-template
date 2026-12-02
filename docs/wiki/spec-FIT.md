# Fit: what's delivered is what's written, and nothing else
Principle: 2 Sensed

Principle 2, Sensed · a draft from 12-02, not approved · 0 of 2 tools adopted, 0 in use today

*What it is:* Part of every goal's steps, from my request to the merge. It has no command of its own.

### Problem

- In my words (12-02): "we're not good at finding out the gap between what has to be delivered and ... the requirement".
- In my words (12-02): "Not just the requirements. From now on, I will say the entire PRD is important."
- On 12-01 the hourly email met all its done lines, yet the real email was wrong. On 12-01 and 12-02, reviews caught three changes nobody asked for before commit (owner picks ranked first, stored counts refreshed, a release-notes guard removed). Goals prove their own lines, not my pages; nothing checks the Non-goals, and 99 of 191 success metrics read "not measured".

### Where it runs

| Where | What happens there |
|---|---|
| When I start a task | The loop proposes one text change across the principles and every section of the pages, with the task's brief, and I approve it once. |
| When a goal freezes | It takes its two lists from within the task's brief, without asking me. |
| At review | The reviewer asks whether the diff does anything the done lines don't ask for, or the task's "Not in this task" list or a Non-goal rules out. |
| Before merge | The gap reading checks each named requirement on the real output, and each touched page's sections against what was built. |
| In the docs check | Every promise line has a check, or is listed in its page's one open finding, counted for each section. |
| In Health's scheduled run | Every success metric is measured by its script, and the page shows the result. |
| At a release cut | The release shows how much is delivered as written. |

### Functional requirements

- **FIT-1** (New) When I start a task or ask for something, the loop works out every change it needs in the principles and in each section of the feature pages, and shows me that with the task's brief as one change. I approve once, for the task, and its goals then start without asking me.
- **FIT-2** (New) A task's brief has two lists: "In this task", the requirement IDs it delivers and the success metrics it must move, and "Not in this task", which starts from the Non-goals of every feature it touches. Each goal freezes its own two lists from within them, or it can't freeze.
- **FIT-3** (New) The reviewer asks of every diff: does it do anything the done lines don't ask for, or anything the task's "Not in this task" list or a touched feature's Non-goal rules out? A yes fails the review. An idea beyond the done lines becomes a decision record, never code in that goal.
- **FIT-4** (New) Each requirement states its proof on the real output before the build, and that proof is kept as a test that runs again on later changes. Every pull request attaches a sample of that real output beside each requirement it serves. An output-shaped feature keeps one golden sample I approved.
- **FIT-5** (New) Before merge, a gap reading marks each requirement the goal names as built, tested and visible in the real output, with evidence, and checks that every section of each page the goal touched still matches what was built. An empty mark or a mismatch blocks the merge unless I accept it as a known gap.

### Non-functional requirements

- **FIT-6** (New, Sensed) Each feature, task and release shows "delivered as written: N of M", computed, never typed, on the feature page's header, in the Viewer and in the check-in. A release is not cut while a gap is unlisted.
- **FIT-7** (New, Sensed) Every line of a feature page that promises something, a requirement, a non-goal, a metric or a setting, has a check, or is listed in that page's one open finding. Each page shows "checked: N of M lines" for each section, computed, never typed.
- **FIT-8** (New, Sensed) Every success metric shows today's value, measured by a script that Health runs, and never typed. A requirement whose value misses its target, or isn't measured, is a gap: it is listed in its page's open finding and counts against "delivered as written".

### Non-goals

- It doesn't decide what I ask for, or rewrite my requirements (Feature pages, FEAT-4).
- It doesn't replace the reviewer's own checks (Reviewer).
- It doesn't add a "Goals" section to feature pages: the requirements are the goals (FEAT-1).
- It doesn't run the findings flow: a page's unchecked lines are filed as one finding and settled by the Findings page (FIND-1 to FIND-4).
- It doesn't change which files a goal may touch (Goals).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| FIT-1 | Goals started from a task I didn't approve, or whose proposed change missed a page section a second reader found. | 0 | Not measured yet; I approve each goal's start today. |
| FIT-2 | Goals frozen with lists outside their task's brief, or tasks whose "Not in this task" misses a touched feature's Non-goal. | 0 | Goals freeze with done lines only. |
| FIT-3 | Merged changes that do something their done lines don't ask for, or their task's list or a touched Non-goal rules out. | 0 | Not measured yet; three were caught before commit on 12-01 and 12-02. |
| FIT-4 | Merged pull requests with no real-output sample, or with a requirement proof not kept as a test. | 0 | Not measured yet. |
| FIT-5 | Requirements merged with an empty mark, or pages merged with a section that no longer matches, that I didn't accept as a known gap. | 0 | The Viewer shows 2 built, 114 credited, 75 missing of 191. |
| FIT-6 | Releases cut with an unlisted gap. | 0 | Not measured yet. |
| FIT-7 | Promise lines neither checked nor listed in their page's open finding. | 0 | Not measured yet; Non-goals have no checks. |
| FIT-8 | Success metrics whose Today is typed, not measured by a script. | 0 | 99 of 191 read "not measured"; the rest are typed. |

### Tests

| ID | Test |
|---|---|
| FIT-1 | A request needing a new non-goal and a changed metric gets one proposed change touching both sections. |
| FIT-1 | A request the pages already cover freezes with no text change and names the lines it serves. |
| FIT-1 | A section a second fresh reader finds missing is added before I see the change. |
| FIT-1 | A goal can't freeze from text I didn't approve. |
| FIT-1 | A goal of a task I approved starts with no question to me, a safety class excepted. |
| FIT-1 | A request that changes what a principle promises gets a proposed principle revision, shown apart for my word alone. |
| FIT-2 | A goal with no requirement IDs, or no "Not in this goal" list, can't freeze. |
| FIT-2 | A task touching a feature has that feature's Non-goals on its "Not in this task" list. |
| FIT-2 | A goal whose lists go beyond its task's brief can't freeze. |
| FIT-3 | A goal whose diff adds one behaviour its done lines don't ask for fails review. |
| FIT-3 | The extra idea from that review is filed as a decision record. |
| FIT-3 | A diff doing what a touched feature's Non-goal, or its task's "Not in this task" list, rules out fails review. |
| FIT-4 | A goal can't start its build while a requirement it serves has no stated proof. |
| FIT-4 | A later change that breaks a requirement's proof fails its tests, even when it names another requirement. |
| FIT-4 | A pull request missing the real-output sample for a requirement it serves is refused. |
| FIT-4 | An output-shaped feature with no golden sample I approved is refused. |
| FIT-5 | A goal whose real output lacks a named requirement can't merge until I accept the gap. |
| FIT-5 | An output that lacks a section its golden sample has fails the gap reading. |
| FIT-5 | A goal that changes a behaviour while the page's "Where it runs" still describes the old way can't merge. |
| FIT-6 | The count shows on the feature page's header, in the Viewer and in the check-in, and no one types it. |
| FIT-6 | A release cut with an unlisted gap is refused. |
| FIT-7 | A non-goal neither checked nor listed in its page's open finding fails the docs check. |
| FIT-7 | A line counts as checked only when a test seen failing names it. |
| FIT-7 | A page's uncovered lines are filed as one finding, and a line seen again adds nothing new. |
| FIT-7 | The "checked: N of M lines" count shows for each section, computed, and no one types it. |
| FIT-8 | A Today typed by hand fails the docs check. |
| FIT-8 | A non-functional requirement measured over its target shows as a gap. |
| FIT-8 | A metric still unmeasured after its goal merged is listed in its page's open finding. |
| FIT-8 | A task whose metrics haven't met their targets can't close as done. |

### Settings

- This feature names no setting.

### Reference

- adapted: [IEEE 29148 requirements traceability](https://standards.ieee.org/ieee/29148/6937) Each requirement traces to its proof.
- adapted: [Golden-master testing](https://en.wikipedia.org/wiki/Characterization_test) A sample I approved is the reference for output-shaped features.

### Revisions

- Draft 1, 2026-12-02: new page from my C1453 priorities; widened by my C1464 words to the whole page and enforced non-goals, and by my C1471 and C1473 words to measured metrics and approval at the task level.
