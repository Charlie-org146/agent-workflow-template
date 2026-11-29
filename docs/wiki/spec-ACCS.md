# Least access: the loop works as its own app, with only what it needs
Principle: 6 Private and guarded

Principle 6, Private and guarded · approved by you on 11-24 · 2 of 3 tools adopted, 1 in use today

*What it is:* Settings on GitHub, and hooks in every session.

### Problem

- Automation with broad access can do damage.
- The loop works as my account today, so whatever it does on GitHub, it does as me.

### Where it runs

| Where | What happens there |
|---|---|
| On every call to GitHub | The loop uses its own GitHub App's token. |
| In every GitHub Actions workflow | The workflow's permissions block limits what it can do. |
| In every worker session | A hook refuses a write outside the goal's own files and state. |
| In a check-in and in every routine | Each runs under its own allow and deny list. |

### Functional requirements

- **ACCS-1** (New) The loop works on GitHub as its own GitHub App, never as me, with only the access it needs: code, pull requests, issues and the project, and nothing in the repo's settings.
- **ACCS-2** (New) Every GitHub Actions workflow declares its permissions, and none asks for more than its job needs.
- **ACCS-3** (New) A worker touches only its own goal's branch and state. It can't widen its files or its budget, and it can't resume itself.
- **ACCS-4** (New) A check-in never edits, commits or pushes. Each routine declares what it may and may not do, and keeps its prompt on the machine.
- **ACCS-5** (New) Nothing is written outside without my say. A hand tool that writes to GitHub previews by default, and writes only when it's run live.

### Non-functional requirements

- None.

### Non-goals

- It doesn't protect the branches (Guards does).
- It doesn't decide what only I may decide (Safety classes does).
- It doesn't say who approves what I write (FEAT-4 does).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| ACCS-1 | Things the loop did on GitHub as my account. | 0 | The loop works as my account. |
| ACCS-2 | Workflows with no permissions block, or with write access they don't use. | 0 | Every workflow on main declares its permissions. |
| ACCS-3 | Workers that touched another goal's state or widened their own scope. | 0 | Not measured yet. |
| ACCS-4 | Check-ins or routines that wrote outside their allow list. | 0 | Not measured yet. |
| ACCS-5 | Outside writes with no say of mine on record. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| ACCS-1 | The loop's app can't change a ruleset, a secret or a repo setting. |
| ACCS-1 | No session the loop starts can use my own login. |
| ACCS-2 | A workflow with no permissions block fails health. |
| ACCS-3 | A worker that edits a file outside its goal's list is refused. |
| ACCS-3 | A worker can't raise its own budget or resume itself. |
| ACCS-4 | A check-in session that tries to commit is refused. |
| ACCS-4 | A routine that does something outside its allow list is stopped and flagged. |
| ACCS-5 | A tool that writes to GitHub shows a preview unless it's run live. |

### Settings

- This feature names no setting.

### Reference

- adopted: [GitHub Apps](https://docs.github.com/en/apps) The loop's own identity, with least access. Not in use yet.
- adopted: [GitHub Actions `permissions`](https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/controlling-permissions-for-github_token) Each workflow declares what it may do. In use today.
- adapted: [NIST SP 800-53 AC-6](https://csrc.nist.gov/CSRC/media/Projects/risk-management/800-53%20Downloads/800-53r5/SP_800-53_v5_1-derived-OSCAL.pdf) Least privilege.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
