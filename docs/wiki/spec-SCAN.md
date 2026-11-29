# Private-name scan: nothing private leaves the machine
Principle: 6 Private and guarded

Principle 6, Private and guarded · approved by you on 11-24 · 2 of 2 tools adopted, 1 in use today

*What it is:* A tool of its own, run inside the quick checks and before every post.

### Problem

- One leaked name, path or key in public history can't be taken back.
- On 11-23 a public issue carried a guard's refusal text in its edit history, and deleting it is still on my list.

### Where it runs

| Where | What happens there |
|---|---|
| In a goal's build step | pre-commit runs it before every commit, with gitleaks for keys. |
| Before any text is posted to GitHub | Every session scans an issue, a comment or a pull request body before it posts. |
| At the push and on the pull request | GitHub push protection and GitGuardian check for keys (GOAL-9). |
| In GitHub Actions | It runs with an empty list, so the list itself never leaves. |
| As a tool | One command scans any file or text. |

### Functional requirements

- **SCAN-1** (New) The private-name scan covers everything that leaves the machine, from any session: every commit, push, pull request, issue and comment.
- **SCAN-2** (New) The scan runs as gitleaks rules. The list of private names is a file on the machine that is never committed, and GitHub Actions runs with an empty list.
- **SCAN-3** (New) Private files, the mail address and keys stay on the machine and are never copied. A backup and a release package hold none of them.

### Non-functional requirements

- **SCAN-4** (New, Private) A refusal by the scan never repeats the private text it found. It names the file and the line.

### Non-goals

- It doesn't decide what is private. The list is mine.
- It doesn't state a goal's privacy target (GOAL-9 does).
- It doesn't audit the code a goal writes for security flaws.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| SCAN-1 | Things pushed or posted with no scan on record. | 0 | The scan is one hand-written, untracked git hook, run on commits. |
| SCAN-2 | Copies of the private list off the machine. | 0 | The list sits inside the untracked hook. |
| SCAN-3 | Private files, addresses or keys found in a commit, a package or a backup. | 0 | 0 found on 11-23. |
| SCAN-4 | Refusal messages that contain a private name. | 0 | On 11-23 one public issue carried a guard's refusal text in its edit history (#5876). |

### Tests

| ID | Test |
|---|---|
| SCAN-1 | A comment with a planted private name is refused before it's posted. |
| SCAN-1 | A commit with a planted private name is refused. |
| SCAN-2 | A commit that adds the private list is refused. |
| SCAN-2 | A GitHub Actions run sees an empty private list. |
| SCAN-3 | A backup holds no key and no private list. |
| SCAN-3 | The package built at a release holds no private file. |
| SCAN-4 | A refusal for a planted private name shows the file and the line, not the name. |

### Settings

- This feature names no setting.

### Reference

- adopted: [gitleaks](https://github.com/gitleaks/gitleaks) The private-name scan runs as gitleaks rules. Not in use yet.
- adopted: [GitHub Actions](https://docs.github.com/en/actions) Runs with an empty private list. In use today.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
