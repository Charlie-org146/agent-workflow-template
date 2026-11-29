# Cheapest means: the lightest check and the smallest agent that do the job
Principle: 4 Cheap

Principle 4, Cheap · approved by you on 11-24 · 0 of 1 tools adopted, 0 in use today

*What it is:* A rule read when a step starts, and when the checks table is written.

### Problem

- A one-pass review doesn't need the largest model, and a generated table doesn't need two readers.
- Every step runs on one default command, whatever it is doing.

### Where it runs

| Where | What happens there |
|---|---|
| When a step starts | The step runs on the agent profile that its kind and the goal's size map to. |
| In the checks table | Each light form names the cheapest means that still covers its risk (Checks by size). |

### Functional requirements

- **MEANS-1** (Reviewed) A light form uses the cheapest means that still covers its risk. For example, a mechanical shape check for generated files instead of two readers, or a smaller model for one-pass reviews. Each form says what it gives up.
- **MEANS-2** (New) Each step runs on the cheapest agent profile that does its job. One setting maps every step and goal size to a profile, and a step that falls back to another profile says so and records its tokens.

### Non-functional requirements

- None.

### Non-goals

- It never drops a fixed check or a safety class to save tokens.
- It doesn't decide which checks a size runs (Checks by size does).
- It doesn't use an agent or a model the settings don't name.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| MEANS-1 | Light forms with no stated coverage. | 0 | Not measured yet. |
| MEANS-2 | Steps run on a profile other than the mapped one with no fallback on record. | 0 | The settings name one default command for every step. |

### Tests

| ID | Test |
|---|---|
| MEANS-1 | A wiki table regeneration passes a shape check with no reader run, and the record names the form. |
| MEANS-2 | A small goal's review runs on the profile the setting maps to it. |
| MEANS-2 | A step that falls back to another profile warns, and its tokens are recorded under the profile that ran. |

### Settings

- This feature names no setting.

### Reference

- adapted: [FinOps: unit economics](https://www.finops.org/framework/) Spend the least that still does the job.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.

---
