# Red team: an outside look at the live operation, on one form
Principle: 9 Self-improving

Principle 9, Self-improving · text approved by you on 11-24, moved here from Sensed on 11-25; RED-6 and RED-7 are a draft from 11-25 · 1 of 5 tools adopted, 0 in use today

*What it is:* A routine inside the operation session.

### Problem

- The operation can be busy and wrong at once: on 11-23 a day went to tool fixes while my tasks waited.
- A red team with no fixed form repeats itself, and three of its findings on 11-23 were wrong.

### Where it runs

| Where | What happens there |
|---|---|
| In the operation session | Every `60 minutes` it starts a fresh reviewer, even when nothing on GitHub has changed. |
| On the board | The Red team section shows the latest pass. |
| In the check-in | The check-in carries the top risk and any verdict that changed. |
| In a goal's plan step | One pass on the final plan, before the build gate. Each break is fixed, filed as a deliver-first line, or waits if it is on the safety list. |

### Functional requirements

- **RED-1** (New) Every `60 minutes` a fresh-context reviewer red-teams the live operation, even when nothing on GitHub has changed. It only reads: the board, the pull requests, the issues and the machine logs.
- **RED-2** (New) Each pass fills one RAID log: the top risk, the assumptions that failed a check, the issues that block most, and what is waited for and who owns it.
- **RED-3** (New) Each pass gives a verdict for each principle: its headline measure against its target, with the reviewer's reason.
- **RED-4** (New) Each pass ends with planning suggestions, each naming the goal, task or release it would change. The operation session checks every item against GitHub before acting, and answers each suggestion in the same pass: taken, or why not.
- **RED-6** (Draft) Each goal's final plan gets one red-team pass before its build, from a fresh-context reader, against every principle. The pass doesn't run again after the plan is fixed: the build's review checks the fixes.

### Non-functional requirements

- **RED-5** (New, Cheap) A pass doesn't repeat itself. An item that stands unchanged from the last pass is carried by a count, not written again.
- **RED-7** (Draft, fast) A goal's red-team break never stops it. A break that makes the plan wrong is fixed in the plan or the build. Every other break becomes a deliver-first line that I settle at the cut. Only the safety list waits.

### Non-goals

- It doesn't gate a plan or a report (Reviewer does).
- It doesn't change the plan itself. The operation session does, or says why not.
- It doesn't file what it finds. A confirmed item becomes a finding (Findings).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| RED-1 | Passes missed, plus passes run without a fresh reviewer. | 0 | On 11-23 it ran hourly from a timer in the operation session. The wiki says every 15 minutes. |
| RED-2 | Passes not in the form. | 0 | There is no fixed form. |
| RED-3 | Passes that leave a principle without a verdict. | 0 | Not measured yet. |
| RED-4 | Suggestions with no answer, plus items acted on without a check. | 0 | Three findings on 11-23 were wrong and were rejected after a check. |
| RED-5 | Items rewritten from the last pass with nothing changed. | 0 | Overnight on 11-22 the reruns mostly reworded the same breaks. |
| RED-6 | Goals whose built plan had no red-team pass, or more than one. | 0 | Not measured. On 11-25 one goal's plan had five passes and another's four, each finding new small defects. |
| RED-7 | Minutes goals waited on a red-team break that isn't on the safety list. | 0 | Not measured. Until 11-25 every goal's breaks waited for my word, one goal at a time. |

### Tests

| ID | Test |
|---|---|
| RED-1 | A pass runs a real reviewer even when nothing on GitHub has changed. |
| RED-1 | A red-team reviewer that tries to write is stopped. |
| RED-2 | The top risk comes from a premortem, and names its likelihood, its impact and its owner. |
| RED-2 | An assumption the plan rests on is checked against GitHub, and a failed one is listed. |
| RED-2 | The issue that blocks most is the step holding the oldest items on the board. |
| RED-2 | A dependency names what is waited for and who owns it. |
| RED-3 | A principle whose measure misses its target gets a failing verdict, naming the goal or task behind it. |
| RED-4 | Each suggestion is answered as taken or why not in the same pass, and both show on the board. |
| RED-4 | A finding the check disproves is marked wrong, with the evidence. |
| RED-5 | An unchanged item shows once, with how many passes it has stood. |
| RED-6 | Given a goal whose plan is fixed after its red-team pass, when its build starts, then no second pass runs, and the build's review lists the fixes it checked. |
| RED-6 | Given a goal with no red-team pass on the plan it is about to build, when its build starts, then the build gate refuses it and names the missing pass. |
| RED-7 | Given three breaks, one that would turn a test red, one about wording and one that weakens a test, when the goal's plan is gated, then the first is fixed in the plan, the second becomes a deliver-first line, and the goal waits only on the third. |
| RED-7 | Given a break about wording in a goal that touches a workflow file, when it is classified, then it isn't on the safety list, because the path alone doesn't make it a safety subject. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `review_every` | 60 minutes | How often the red team looks at the live operation. |

### Reference

- adopted: [RAID log](https://www.apm.org.uk/resources/find-a-resource/raid-log/) The form of each pass: risks, assumptions, issues and dependencies. Not in use yet.
- adapted: [Premortem](https://en.wikipedia.org/wiki/Pre-mortem) How the top risk is found: assume the plan failed, and say why.
- adapted: [Key assumptions check](https://www.cia.gov/resources/csi/static/Tradecraft-Primer-apr09.pdf) Each thing the plan takes for granted is listed and tested.
- adapted: [Kanban Guide: work item age](https://kanbanguides.org/english/) The bottleneck is where the oldest items sit.
- adapted: [Google SRE: service level objectives](https://sre.google/sre-book/service-level-objectives/) A verdict is a measure against its target.

### Revisions

- Draft 3, 2026-11-25: moved from Sensed to principle 9, Self-improving, and two new lines for a goal's own red team, RED-6 and RED-7, from your words. RED-1 to RED-5 are unchanged. The move and the two lines are not approved.
- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
