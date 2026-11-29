# Principles: a short list of rules I set, that every feature serves
Principle: 1 Guided

Principle 1, Guided · approved by you on 11-24 · 1 of 3 tools adopted

PRIN-3 and PRIN-7 were edited on 11-25 for a ninth principle. Those two lines aren't approved.

### Problem

- I can't judge a feature unless I know which rule it serves, and how well that rule is met.
- Without a fixed list, rules multiply and overlap, and nothing tells me which ones are weak.

### Where it runs

| Where | What happens there |
|---|---|
| In the repo | One page lists the principles, and I'm its code owner. |
| In README and on the wiki's Home | The picture is generated from the pages. |
| In health and the red team | Each principle gets a verdict from its headline measure. |

### Functional requirements

- **PRIN-1** (New) There is one fixed list of principles, in a fixed order. Each has a number, a name, a short statement and one headline measure, and it's written, reviewed and revised by the same rules as a requirement.
- **PRIN-2** (New) Every feature serves exactly one principle, and a principle holds at most `5` features. Principle 1 holds the concepts (goal, task, principle, feature, release); every other principle holds the mechanisms for one aspect of them. Each feature says where it runs: in a step of a goal, in a routine, or as a tool of its own.
- **PRIN-3** (Edited) Every non-functional requirement names the one aspect it serves: sensed, fast, cheap, small, private, portable, autonomous or self-improving. For one concept and one aspect there is at most one target, written once, on the concept's page, with a number.
  - *What changed:* Edited on 11-25 for a ninth principle: the list of aspects gains self-improving.
- **PRIN-4** (New) Each headline measure has a target and today's value, taken from real runs and never typed. Where a requirement already carries that target, the measure points at it. Each principle also shows its adoption: the share of its features' tools that are adopted.
- **PRIN-5** (New) README and the GitHub wiki's Home show the same picture, generated from the pages: every principle with its statement, its headline measure, its adoption and its features, and the grid of targets. Home also shows today's values, refreshed without a pull request. Nobody types any of it.

### Non-functional requirements

- **PRIN-6** (New, Sensed) Every headline measure is at most `1 day` old, and says when it was measured.
- **PRIN-7** (Edited, Small) The list stays short: at most `9` principles, each stated in at most `3` sentences.
  - *What changed:* Edited on 11-25 for a ninth principle: the limit is 9 principles, and you approved 8. The number is the setting principles_max.

### Non-goals

- It doesn't define a feature page, or how text is reviewed (Features does).
- It doesn't hold the mechanisms that make the loop fast, cheap or safe (each aspect's features do).

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| PRIN-1 | Principles changed without a revision by my word. | 0 | Not measured yet |
| PRIN-2 | Features under no principle or under two, plus principles holding more features than the limit. | 0 | 0 in this draft |
| PRIN-3 | Non-functional requirements with no aspect or with two, plus targets written on two pages. | 0 | 0 on these five pages. The aspect pages still repeat some targets. |
| PRIN-4 | Principles whose headline measure has no target or no value, or that show no adoption figure. | 0 | Main shows Adoption and Confidence for each principle, and no headline measure. |
| PRIN-5 | Differences between README, Home and the pages. | 0 | Not measured yet |
| PRIN-6 | Share of headline measures refreshed within the age limit. | 100% | Not measured yet |
| PRIN-7 | Principles beyond the limit, plus statements over the sentence limit. | 0 | 1: principle 2 has five sentences. |

### Tests

| ID | Test |
|---|---|
| PRIN-1 | A commit that edits a principle's statement with no revision fails the docs check. |
| PRIN-1 | A principle with no headline measure fails the docs check. |
| PRIN-2 | A feature listed under two principles, or under none, fails the docs check. |
| PRIN-2 | A feature added to a principle that is already at its limit is refused. |
| PRIN-2 | A feature with nothing under Where it runs fails the docs check. |
| PRIN-3 | A non-functional requirement with no aspect named fails the docs check. |
| PRIN-3 | Two requirements for the same concept and aspect fail the docs check. |
| PRIN-4 | A headline measure with no target fails the docs check. |
| PRIN-4 | A question to me that names a file, a tool flag or a setting is counted, and the count shows on the board. |
| PRIN-4 | A principle's adoption figure is the average of its features' figures, and a hand-edited one fails the docs check. |
| PRIN-5 | A hand-edited figure in README fails the docs check. |
| PRIN-5 | README and Home render the same principle sections. |
| PRIN-5 | Refreshing today's values on Home changes no file on main. |
| PRIN-6 | A measure older than `1 day` shows as stale on the board. |
| PRIN-7 | A principle beyond the limit fails the docs check. |
| PRIN-7 | A statement one sentence over the limit fails the docs check. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `principles_max` | 9 | The most principles on the list. |
| `principle_max_sentences` | 3 | The most sentences in a principle's statement. |
| `principle_max_features` | 5 | The most features one principle holds. |
| `measure_max_age` | 1 day | A headline measure older than this shows as stale. |

### Reference

- adopted: [GitHub wiki](https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis) Home is published there, with today's values.
- adapted: [ISO/IEC 25010, the product quality model](https://www.iso.org/standard/35733.html) Quality characteristics are named once and applied to every part. The aspects are that idea.
- adapted: [Google SRE: service level objectives](https://sre.google/sre-book/service-level-objectives/) One indicator with a target per objective. The headline measures are that idea.

### Revisions

- Draft 7, 2026-11-25: PRIN-3 and PRIN-7 edited for a ninth principle.
- Draft 6, 2026-11-24: every feature says where it runs.
- Draft 5, 2026-11-24: main as staging, and a production branch that only a release changes.
- Draft 4, 2026-11-24: your five adoptions written in.
- Draft 3, 2026-11-23: your two rules applied, numbers as settings and tools named.
- Draft 2, 2026-11-23: written by operation-top from your review.

---
