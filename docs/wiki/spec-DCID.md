# Decisions: every choice the spec didn't settle is kept and offered back to it
Principle: 9 Self-improving

Principle 9, Self-improving · a draft from 11-25, not approved · 1 of 3 tools adopted, 1 in use today

*What it is:* Part of a goal's steps, and a routine in the operation session.

### Problem

- I can only write down what I approve today. Most choices are made later, while a goal is planned, built and reviewed, and I can't define those line by line in advance.
- Those choices sit in session logs and messages. They don't reach the pull request or the feature, so the spec drifts from what's built, and the same question gets decided again.
- I want every decision kept, and offered back to me as a change to a feature or a principle, so I can clean them up in one pass.

I drafted these three lines from your words on 11-25. Replace them with your own.

### Where it runs

| Where | What happens there |
|---|---|
| In a goal's plan, build and review steps | A choice the spec doesn't settle is written into the goal's records and committed with the step. |
| In a goal's PR step | The pull request lists the records. Each one that would change the spec opens or adds to a spec-change issue. |
| In the operation session | Its own decisions are recorded the same way, on the task or goal they concern, and the check-in lists the new spec-change issues. |
| On the board | One list of open spec-change issues, grouped by feature. |
| At the release cut | The cut is refused while a spec-change issue raised by the release's goals is open. |

### Functional requirements

- **DCID-1** (Draft) A decision is a choice a goal or the operation session makes that no Reviewed requirement settles. Each one is recorded when it's made, as a short decision record: the question, the options, the choice and the reason. A choice that goes against a Reviewed requirement isn't a decision: it stops and asks me.
- **DCID-2** (Draft) A goal's records are listed on its pull request, and the operation session's on the task or goal they concern. Each record says what it would change in the spec: nothing, a new requirement, or a change to a named requirement or principle, with the proposed text.
- **DCID-3** (Draft) A record that would change the spec opens one GitHub issue labelled spec-change, with the proposed text and a link to its pull request. It's a finding (FIND-1), so it sits on its feature's Backlog milestone until I settle it. The same decision seen again adds to that issue.
- **DCID-4** (Draft) I'm told about each spec-changing decision once, and no goal waits for my answer. The check-in lists the new ones since the last, each with what it would change, and the board lists every open one, grouped by feature.
- **DCID-5** (Draft) For each feature, the loop gathers its open spec-change issues into one pull request that edits the page with the proposed text. What I approve lands on the page (FEAT-4), and what I reject closes with my reason. A minor or major release is cut only when none raised by its goals is open.

### Non-functional requirements

- **DCID-6** (Draft, Self-improving) No question is decided twice. When a goal meets a question that a settled record already answers, it uses that answer and points at the record.
- **DCID-7** (Draft, Autonomous) Recording a decision never stops a goal. No decision record puts a question to me before the merge.
- **DCID-8** (Draft, Portable) No decision is held only in a session. A goal's records are committed on its branch with the step that made them, so a crash or a restart loses none.

### Non-goals

- It doesn't let a goal go against a Reviewed requirement. That stops and asks me (Questions).
- It doesn't record what a requirement already settles, or each routine step. The step log does that (GOAL-4).
- It doesn't handle a step that went wrong. That gets its cause and its suggested fix (GOAL-5, Findings).
- It doesn't change a page. Only a pull request I approve does (FEAT-4).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| DCID-1 | Choices in a merged goal's change that its reviewer found unrecorded. | 0 | Not measured. The operation session logs its decisions in a file outside the repo, about 1,800 so far, and goals name some in their pull requests. |
| DCID-2 | Records with no line saying what they would change in the spec. | 0 | Not measured. No record says it today. |
| DCID-3 | Spec-changing records with no spec-change issue. | 0 | Not measured. The label doesn't exist yet. |
| DCID-4 | Spec-change issues not listed in the first check-in after they opened. | 0 | Not measured. The check-in lists the operation session's decisions, without what each would change. |
| DCID-5 | Minor or major releases cut with an open spec-change issue raised by their goals. | 0 | Not measured. |
| DCID-6 | Decisions that repeat a question a settled record answers. | 0 | Not measured. |
| DCID-7 | Goals that waited on me because of a decision record. | 0 | Not measured. |
| DCID-8 | Decision records lost at a crash or a restart. | 0 | Not measured. A decision made in a session and not yet logged is lost when it restarts. |

### Tests

| ID | Test |
|---|---|
| DCID-1 | Given a goal whose change picks one of two designs that no Reviewed requirement settles, when its done report lists no record of that choice, then the reviewer fails the report and names the choice. |
| DCID-1 | Given a choice that goes against a Reviewed requirement, when a goal tries to record it as a decision, then the record is refused and the goal asks me. |
| DCID-2 | Given a record marked as a change with no requirement ID or no proposed text, when it's written, then it's refused and the message names what's missing. |
| DCID-3 | Given a record marked as a new requirement, when the goal's pull request opens, then one spec-change issue exists with the proposed text and a link to the pull request. |
| DCID-3 | Given the same decision in a second goal, then a comment is added and no second issue opens. |
| DCID-4 | Given two spec-change issues opened since the last check-in, when the next check-in is written, then it lists both with what each would change, and neither is listed again in the one after. |
| DCID-5 | Given a release whose goals raised a spec-change issue that is still open, when the cut runs, then it's refused and names the issue. |
| DCID-5 | Given my approval of the gathering pull request, then the page shows the text and the issue is closed with a link to it. |
| DCID-6 | Given a settled record on a question, when a later goal's plan meets the same question, then its record points at the settled one and no new issue opens. |
| DCID-7 | Given a goal that records three decisions, when it runs to merge, then it asks me no question because of them. |
| DCID-8 | Given a goal's session killed after a decision is recorded, when the goal resumes, then the record is on its branch and shows on its pull request. |

### Settings

- This feature names no setting.

### Reference

- adapted: [Architecture decision records](https://adr.github.io/) A record's shape: the question, the options, the choice and the reason, kept with the code. Not in use yet.
- adopted: [GitHub issues and milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones) Holds each spec-change issue. In use today.
- adapted: [Rust's RFC process](https://rust-lang.github.io/rfcs/) A change to the rules is proposed with its exact text and accepted or rejected in the open, and the rejected ones are kept so the question isn't reopened. Not in use yet.

### Revisions

- Draft 1, 2026-11-25: a new page, from your words on a self-improving principle.
