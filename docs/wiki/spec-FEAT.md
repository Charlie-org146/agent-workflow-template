# Features: one unit I can read, review and test
Principle: 1 Guided

Principle 1, Guided · approved by you on 11-24 · 3 of 5 tools adopted

### Problem

- A Reviewed mark should mean I saw that exact text. Today a mark can be set on text I never read, and one edit can un-review a whole page.
- I can't say what a requirement is for, or how I'd know it works, unless its metric and its test sit beside it.

### Where it runs

| Where | What happens there |
|---|---|
| In the repo | Each feature is one source file in docs/wiki, and I'm its code owner. |
| On the GitHub wiki | The published page adds the generated parts. |
| In a pull request | A change to a page waits for my approving review. |
| In the quick checks and health | The docs check reads every page. |

**Who writes what**

| Thing | Who writes it | Who can change it | Enforced by | Today |
|---|---|---|---|---|
| Principles, features, requirement text | AI drafts, I approve | only with my approval | GitHub: code owners and my approving review (FEAT-4) | by rule only |
| Test cases (the Tests table on each page) | me | only me | the same (FEAT-4) | by rule only |
| Test code | AI | AI, but each test carries out one of my cases | the docs check (TEST-2) | not built |
| Code, plans, briefs | AI | AI | reviews and the red team | in use |
| Merges and pushes | AI, under my standing approval | — | my standing-approve rule and the merge checks | in use |
| Releases, privacy, the Rules page | me | me | my rules | in use, by hand |

**Run moments and who checks**

| Field | Value | Meaning |
|---|---|---|
| Runs | before merge | The case's test runs on a goal's pull request, before it is merged. |
| Runs | daily on main | The case's test runs in the scheduled run on main, every day. |
| Checked by | script | A test carries the case out, on GitHub Actions. |
| Checked by | owner | The owner checks the case by hand and writes the date of the latest check on its page. |

### Functional requirements

- **FEAT-1** (Changed) A feature is one page with one promise, under exactly one principle, written as one source file in docs/wiki. Its sections, in this order: Problem, Where it runs, Functional requirements, Non-functional requirements, Non-goals, Success metrics, Tests, Settings, Reference, Revisions. The published GitHub wiki page adds what is generated: today's values, test results, settings and revisions.
  - *What changed:* The metrics and the tests are two tables after the requirements, one row per requirement. Adds Where it runs and Settings. The source file holds only what I write, and the GitHub wiki page adds the generated parts, so a refreshed number never needs my approval.
- **FEAT-2** (Changed) Each requirement is one flat statement with one success metric, with a target and today's value. Its test cases are mine, each given, when, then, with when it runs from case-runs.tsv and who checks it from case-checkers.tsv; the loop never adds or changes one. One with none shows as not checked. A changeable number is a setting it names.
  - *What changed:* Adds "flat", today's value and the last sentence, which is your rule on numbers. The limit of five moves to FEAT-8.
- **FEAT-3** (New) Every requirement has a permanent ID that's never reused or renumbered. Tests, issues and pull requests point at that ID.
- **FEAT-4** (Changed) Only my approval makes a requirement or a test case Reviewed, given as a GitHub review. I'm the code owner of the spec pages with their test cases, the release briefs and the settings file, so a change to any of them merges only after I approve its latest commit. The loop is its own GitHub App and can't approve.
  - *What changed:* Was: only typed words naming one ID. Now: my approval is a GitHub review of the exact change, and GitHub refuses the merge without it. The loop gets its own GitHub App, so it can't approve for me. A revision is one approved pull request.
- **FEAT-5** (Changed) Every feature names the standard, tool or system it follows, with a link and one tag: adopted, adapted or own. Adopted means in use, proven by a file or a GitHub setting. A requirement built on a tool names it in its text, and a home-made tool where an adopted one exists needs a written reason.
  - *What changed:* Adds that adopted means in use, with proof. Adds your rule on naming the tool. Adds that a home-made tool needs a written reason where an adopted one exists.

### Non-functional requirements

- **FEAT-6** (New, Sensed) Every Reviewed requirement has at least one test case of mine that passes on main: a script case by a passing test, a case checked by me by my latest check. One without shows as "not enforced".
- **FEAT-7** (New, Fast) The docs check runs over the whole spec in under `1 minute`.
- **FEAT-8** (New, Small) A feature stays small enough to review in one sitting: at most `5` functional and `5` non-functional requirements, and at most `60` words in a requirement.

### Non-goals

- It doesn't decide which features ship (Releases does).
- It doesn't list or measure the principles (Principles does).
- It doesn't run the tests (Sensed does).
- It doesn't treat any outside document as the spec. The repo copy is the spec.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| FEAT-1 | Features with a section missing, empty or out of order. | 0 | The docs check on main enforces a different layout, and hand-written and generated text share one file. |
| FEAT-2 | Requirements that are nested, or have no metric, no target, no today's value or no test. | 0 | On main, 25 of 34 requirements have no metric and no test beside them. |
| FEAT-3 | IDs reused or renumbered, plus tests and records that point at no existing ID. | 0 | Not measured yet |
| FEAT-4 | Changes to what I write that reached main without my approving review. | 0 | Not measured yet. The loop works as my account, there is no code owners file, and on 11-23 one typed record marked seven IDs. |
| FEAT-5 | Features with no reference entry, entries with no link or tag, adopted tags with no proof, and home-made tools with no written reason. | 0 | 3 tools tagged adopted on main aren't in use: pre-commit, gitleaks and GitHub push protection. |
| FEAT-6 | Share of Reviewed requirements with a passing test on main. | 100% | 3 of 16 Reviewed requirements have a linked test. |
| FEAT-7 | Time the docs check takes on main. | Under `1 minute` | Not measured yet |
| FEAT-8 | Pages over the requirement limit, plus requirements over the word limit. | 0 | 0 on these five pages. The Fast page holds 8 requirements. |

### Tests

| ID | Test |
|---|---|
| FEAT-1 | A feature with Non-goals placed before its requirements fails the docs check. |
| FEAT-1 | A feature with an empty Problem or Non-goals section fails. |
| FEAT-1 | A Problem with more than `3` lines, or with none from my side, fails. |
| FEAT-1 | The page's header shows how many of its requirements are Reviewed, and nobody types it. |
| FEAT-1 | Refreshing a page's generated parts changes no source file on main. |
| FEAT-2 | A requirement with no metric, or with no test, fails the docs check. |
| FEAT-2 | A metric with no target or no today's value fails. |
| FEAT-2 | A requirement nested under another fails. |
| FEAT-2 | A requirement that names a setting missing from the settings file fails the docs check. |
| FEAT-2 | Changing a setting's value changes the number on every page that names it, and leaves every Reviewed mark in place. |
| FEAT-3 | Removing a requirement retires its ID, and a new requirement with a retired ID fails the docs check. |
| FEAT-3 | A test row linked to an unknown ID fails the check. |
| FEAT-4 | A pull request that changes a spec page, a release brief or the settings file can't merge without my approving review. |
| FEAT-4 | A commit pushed after my approval needs a new approval. |
| FEAT-4 | A pull request that changes the code owners file needs my approval. |
| FEAT-4 | A pull request opened by the loop shows its app as the author, never my account. |
| FEAT-4 | Editing one requirement leaves the others on its page Reviewed. |
| FEAT-5 | A reference entry with no tag fails the docs check. |
| FEAT-5 | A tool tagged adopted with no file or GitHub setting that proves it's in use fails health. |
| FEAT-5 | A tool tagged adopted that no requirement on its page names fails the docs check. |
| FEAT-5 | A plan that adds a home-made tool where an adopted one exists, with no reason written, is refused. |
| FEAT-6 | A Reviewed requirement with no passing test shows as not enforced on its page and on the board. |
| FEAT-7 | The docs check on main finishes in under `1 minute`. |
| FEAT-8 | A page with one functional requirement over the limit fails the docs check. |
| FEAT-8 | A requirement of more than `60` words fails the docs check. |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `page_max_requirements` | 5 | The most functional requirements on one page, and the most non-functional ones. |
| `requirement_max_words` | 60 | The most words in one requirement. |
| `problem_max_lines` | 3 | The most lines in a page's Problem. |
| `docs_check_limit` | 1 minute | The docs check finishes over the whole spec within this. |

### Reference

- adopted: [GitHub code owners with required review](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) My approving review is required on everything I write.
- adopted: [GitHub Apps](https://docs.github.com/en/apps) The loop's own identity, so it can't approve for me.
- adopted: [GitHub wiki](https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis) Each page is published there, with its generated parts.
- adapted: [ISO/IEC/IEEE 29148, characteristics of a requirement](https://www.iso.org/standard/72089.html) Each requirement is singular and verifiable.
- adapted: [INVEST criteria for a work item](https://en.wikipedia.org/wiki/INVEST_(mnemonic)) Small and testable decide when a feature must be split.

### Revisions

- Draft 6, 2026-11-24: every feature says where it runs.
- Draft 5, 2026-11-24: main as staging, and a production branch that only a release changes.
- Draft 4, 2026-11-24: your five adoptions written in.
- Draft 3, 2026-11-23: your two rules applied, numbers as settings and tools named.
- Draft 2, 2026-11-23: written by operation-top from your review.

---
