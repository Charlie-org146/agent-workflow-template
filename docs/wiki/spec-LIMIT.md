# Size limits: code, tests and pages stay inside one size table
Principle: 5 Small

Principle 5, Small · approved by you on 11-24 · 2 of 3 tools adopted, 1 in use today

*What it is:* A rule in the settings, run inside the quick checks and health.

### Problem

- Code, tests and pages grow until nobody can read them, and size limits get met by reformatting instead of real cuts.
- I can't review a page or a script that doesn't fit in one sitting.

### Where it runs

| Where | What happens there |
|---|---|
| In a goal's quick checks | pre-commit's file-size hook refuses a file over its fail line before the push. |
| In health, on the schedule | Health checks main again, and warns on a file past its warning line. |
| On the board | Each limit shows the file nearest to it. |

### Functional requirements

- **LIMIT-1** (New) One table in the settings holds every size limit: scripts, skills, pages, requirements per page, words per requirement, tests and files in the package. A script warns at `19,000 bytes` and fails at `20,480 bytes`, which is the Agensi packaging rule, kept as it is. A skill file holds at most `150 lines`.
- **LIMIT-2** (New) Nothing on main is over its fail line. The quick checks refuse a push that takes a file over it, through pre-commit's own file-size hook, and health checks main again.
- **LIMIT-3** (New) Growth is paid for, never hidden. Reformatting a file only to fit a limit is refused. A file that must grow past its limit is split, or the limit is raised by a pull request I approve.

### Non-functional requirements

- **LIMIT-4** (New, Sensed) The board shows, for each limit, the file nearest to it and how close it is, so growth shows before it fails.

### Non-goals

- It doesn't size goals (Checks by size does).
- It doesn't choose how many requirements a page holds or how long one is (FEAT-8 and PRIN-7 do). It enforces them.
- It doesn't judge whether code is good, only whether it fits.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| LIMIT-1 | Size limits enforced from anywhere but the table. | 0 | The limits sit in separate settings: script bytes, skill lines, test rows and criteria per page. |
| LIMIT-2 | Files on main over their fail line. | 0 | 0. The largest script is 20,479 bytes, one byte under the line. |
| LIMIT-3 | Changes that met a limit by reformatting alone. | 0 | Not measured yet. The largest script sits one byte under its limit. |
| LIMIT-4 | Limits with no nearest file shown. | 0 | Not shown today. |

### Tests

| ID | Test |
|---|---|
| LIMIT-1 | A limit written into a check, and not read from the table, fails health. |
| LIMIT-1 | A script between the warning line and the fail line warns and passes. |
| LIMIT-2 | A push that takes a script past its fail line is refused by the quick checks. |
| LIMIT-2 | Health fails when a file on main is over its fail line. |
| LIMIT-3 | A change that only rewraps a file or shortens its names to get under a limit is refused. |
| LIMIT-3 | Raising a limit needs my approving review. |
| LIMIT-4 | The board lists the file nearest to each limit. |
| LIMIT-4 | A file past its warning line shows on the board as close. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `script_bytes_warn` | 19,000 bytes | A script over this warns. |
| `script_bytes_fail` | 20,480 bytes | A script over this fails. |
| `skill_lines_max` | 150 lines | The most lines in a skill file. |

### Reference

- adopted: [Agensi packaging rules](https://www.agensi.io) The 20 KB limit on a script. In use today.
- adopted: [pre-commit-hooks: check-added-large-files](https://github.com/pre-commit/pre-commit-hooks) Refuses a file over the fail line. Not in use yet.
- adapted: [ESLint `max-lines`](https://eslint.org/docs/rules/max-lines) A fail line for each file.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
