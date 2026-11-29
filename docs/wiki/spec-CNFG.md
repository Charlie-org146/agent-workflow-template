# Settings: every number in one file, with a default and a reason
Principle: 7 Reproducible, portable and adoptable

Principle 7, Reproducible, portable and adoptable · approved by you on 11-24 · 1 of 2 tools adopted, 0 in use today

*What it is:* A file every tool reads, checked in the quick checks.

### Problem

- A number written into a requirement or into code can't be changed without a goal.
- Main has about 60 settings, and only 2 of them say what they're for.

### Where it runs

| Where | What happens there |
|---|---|
| When any tool starts | It reads the layers in order: the template's defaults, the repo's file, the private file. |
| In a goal's quick checks | The settings file is checked against its JSON Schema. |
| On every page | A requirement names a setting, and the page shows its value (FEAT-2). |
| When a setting changes | The change is a pull request I approve (FEAT-4). |

### Functional requirements

- **CNFG-1** (New) Settings come in layers: the template's defaults, the repo's file and a private file on the machine. A later layer overrides an earlier one, and a private setting never appears in a commit.
- **CNFG-2** (New) One JSON Schema gives every setting its name, type, default and one line on what it's for. A quick check refuses a setting the schema doesn't know, and code never holds a default of its own.
- **CNFG-3** (New) One entry page is generated from the committed settings, and two pull requests that each change a setting don't conflict in it.
- **CNFG-4** (New) A limit or a budget is `2` times the usual of the last `20` runs of its kind, never above its ceiling. "Most" is one setting, `9 in 10`, wherever a requirement sets a share.

### Non-functional requirements

- None.

### Non-goals

- It doesn't choose the values. The defaults are mine to change.
- It doesn't say how a requirement names a setting (FEAT-2 does).
- It doesn't hold secrets. A key is never a setting.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| CNFG-1 | Settings read from anywhere but the three layers. | 0 | Not measured yet. |
| CNFG-2 | Settings with no default or no line saying what they're for, plus defaults written in code. | 0 | About 60 settings, 2 of them with a line saying what they're for. Defaults are written in the code that reads them. |
| CNFG-3 | Differences between the entry page and the settings. | 0 | Not measured yet. |
| CNFG-4 | Limits or shares typed into a requirement or into code. | 0 | Limits are typed into the settings by hand, one for every goal. |

### Tests

| ID | Test |
|---|---|
| CNFG-1 | A repo's value overrides the template's default. |
| CNFG-1 | A private setting never appears in a commit. |
| CNFG-2 | A setting that isn't in the schema is refused by the quick checks. |
| CNFG-2 | A setting with no description fails the schema check. |
| CNFG-2 | A default written in code, and not in the schema, fails health. |
| CNFG-3 | Two pull requests that each change one setting don't conflict in the entry page. |
| CNFG-4 | Changing the factor changes every limit on the next run, with no code change. |
| CNFG-4 | A requirement with a typed share fails the docs check. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `usual_window` | 20 | "The usual" for a size is the middle value of this many recent finished goals of that size. |
| `limit_factor` | 2 | A time limit or a token budget is the usual times this. |
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |

### Reference

- adopted: [JSON Schema](https://json-schema.org/) Names, types, defaults and help lines for every setting. Not in use yet.
- adapted: [Twelve-Factor App, factor III Config](https://12factor.net/config) Settings in layers, apart from the code.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
