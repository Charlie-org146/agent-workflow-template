# Health: one read-only check of every rule, principle and page
Principle: 2 Sensed

Principle 2, Sensed · approved by you on 11-24 · 3 of 4 tools adopted, 1 in use today

*What it is:* A tool of its own. The schedule, the quick checks and the release cut also run it.

### Problem

- I can't read every rule and every page myself to see whether the loop still follows them.
- A check that can't fail, or that shows green for something it couldn't read, is worse than no check.

### Where it runs

| Where | What happens there |
|---|---|
| As a tool | One command prints the report, with a verdict for each principle. |
| On the schedule | A GitHub Actions workflow runs it every `4 hours`. |
| In a goal's quick checks | The rules that need only the files, such as page layout and sizes, run before every push. |
| At a release cut | A major needs health green (RLS-1). |
| On the board | The latest verdict for each principle shows there. |

### Functional requirements

- **HLTH-1** (New) Health checks every rule, every principle and every page, and its report gives one verdict per principle. It is deterministic and read-only.
- **HLTH-2** (New) Each rule is proven able to fire, and what health couldn't read is never shown green.
- **HLTH-3** (New) Health computes what the pages show and nobody types: each principle's headline measure and adoption, each requirement's value today, and which Reviewed requirements have no passing test.
- **HLTH-4** (New) Page layout is checked by markdownlint, and the settings file by its JSON Schema. Health adds only the rules no standard tool covers.

### Non-functional requirements

- **HLTH-5** (New, Sensed) Health runs every `4 hours` as a scheduled GitHub Actions workflow. Each run says where it ran and what it skipped, and a missed run is caught up at the next start.
- **HLTH-6** (New, Fast) A full health run finishes within `10 minutes`, and the rules that run in the quick checks fit inside the quick checks' limit.

### Non-goals

- It doesn't run the tests (Tests does).
- It doesn't fix what it finds. Each failure becomes a finding.
- It doesn't judge taste or design. It checks what the pages state.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| HLTH-1 | Rules, principles or pages that no health rule covers. | 0 | Not measured yet. Health is home-made, in twelve rule groups. |
| HLTH-2 | Rules never proven able to fire, plus unread items shown green. | 0 | Not measured yet. |
| HLTH-3 | Figures on a published page that were typed, not computed. | 0 | Health computes Adoption and Confidence for each principle on main. |
| HLTH-4 | Health rules that repeat what an adopted tool already checks. | 0 | No linter runs in the repo. Every layout rule is home-made. |
| HLTH-5 | Scheduled runs missed and not caught up. | 0 | Scheduled every 4 hours on main. |
| HLTH-6 | Share of health runs that finish within the limit. | At least `9 in 10` | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| HLTH-1 | Two health runs on one commit give the same report. |
| HLTH-1 | Health changes no file and no setting. |
| HLTH-1 | A principle with no rule under it shows as unchecked. |
| HLTH-2 | A planted break in each rule group turns health red. |
| HLTH-2 | A page health can't read shows as unread, never as green. |
| HLTH-3 | A hand-edited figure on a published page is replaced at the next run and flagged. |
| HLTH-3 | A Reviewed requirement with no passing test is listed as not enforced. |
| HLTH-4 | A page with its sections out of order fails markdownlint. |
| HLTH-4 | A setting the schema doesn't know fails the schema check. |
| HLTH-5 | A missed run is caught up at the next start, and says what it skipped. |
| HLTH-6 | A health run over its limit shows as missed, with the slowest rule named. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `target_share` | 9 in 10 | What "most" means, wherever a requirement sets a share. |
| `full_run_every` | 4 hours | How often health and the full test set run. |
| `health_limit` | 10 minutes | A full health run finishes within this. |

### Reference

- adopted: [markdownlint](https://github.com/DavidAnson/markdownlint) Page layout, including the order of sections. Not in use yet.
- adopted: [JSON Schema](https://json-schema.org/) Checks the settings file. Not in use yet.
- adopted: [GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) The scheduled run. In use today.
- adapted: [Open Policy Agent](https://www.openpolicyagent.org/) Rules as data, each one testable.

### Revisions

- Draft 2, 2026-11-24: split into features, each saying where it runs.
- Draft 1, 2026-11-24: one page for each principle.
