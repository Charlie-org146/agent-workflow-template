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
| In the quick checks, and as a tool | On every pull request, quick-checks checks my cases' form and allowed values on every page; the whole docs check reads every page when it is run. |

**Who writes what**

| Thing | Who writes it | Who can change it | Enforced by | Today |
|---|---|---|---|---|
| Principles, features, requirement text | AI drafts, I approve | only with my approval | GitHub: code owners and my approving review (FEAT-4) | by rule only |
| Test cases (the Tests table on each page) | me | only me | the same (FEAT-4) | by rule only |
| Test code | AI | AI, but each test carries out one of my cases | the case checker, in my cases' step of quick-checks (TEST-2) | not built |
| Code, plans, briefs | AI | AI | reviews and the red team | in use |
| Merges and pushes | AI, under my standing approval | — | my standing-approve rule and the merge checks | in use |
| Releases, privacy, the Rules page | me | me | my rules | in use, by hand |

**Run moments and who checks**

| Field | Value | Meaning |
|---|---|---|
| Runs | before merge | The case's test runs in the required quick-checks check, on a goal's pull request and again in the merge queue. |
| Runs | daily on main | The case's test runs once a day on main, in its own daily workflow. |
| Checked by | script | A test carries the case out, on GitHub Actions. |
| Checked by | owner | The owner checks the case by hand and writes the date of the latest check on its page. |
| Blocking | yes | A failure of this case fails the required check and blocks the merge. |
| Blocking | no | A failure is listed for me at review and does not block the merge. |

### Functional requirements

- **FEAT-1** (Changed) A feature is one page with one promise, under exactly one principle, written as one source file in docs/wiki. Its sections, in this order: Problem, Where it runs, Functional requirements, Non-functional requirements, Non-goals, Success metrics, Tests, Settings, Reference, Revisions. The published GitHub wiki page adds what is generated: today's values, test results, settings and revisions.
  - *What changed:* The metrics and the tests are two tables after the requirements, one row per requirement. Adds Where it runs and Settings. The source file holds only what I write, and the GitHub wiki page adds the generated parts, so a refreshed number never needs my approval.
- **FEAT-2** (Changed) Each requirement is one flat statement with one success metric, with a target and today's value. Its test cases are mine, each given, when, then, with when it runs from case-runs.tsv, who checks it from case-checkers.tsv, and whether a failure blocks the merge from case-blocking.tsv; the loop never adds or changes one. A failing case that doesn't block is listed for me at review. One with none shows as not checked. A changeable number is a setting it names.
  - *What changed:* Adds "flat", today's value and the last sentence, which is your rule on numbers. The limit of five moves to FEAT-8.
- **FEAT-3** (New) Every requirement has a permanent ID that's never reused or renumbered. Tests, issues and pull requests point at that ID.
- **FEAT-4** (Changed) Only my approval makes a requirement or a test case Reviewed, given as a GitHub review. I'm the code owner of the spec pages with their test cases, the release briefs and the settings file, so a change to any of them merges only after I approve its latest commit. The loop is its own GitHub App and can't approve.
  - *What changed:* Was: only typed words naming one ID. Now: my approval is a GitHub review of the exact change, and GitHub refuses the merge without it. The loop gets its own GitHub App, so it can't approve for me. A revision is one approved pull request.
- **FEAT-5** (Changed) Every feature names the standard, tool or system it follows, with a link and one tag: adopted, adapted or own. Adopted means in use, proven by a file or a GitHub setting. A requirement built on a tool names it in its text, and a home-made tool where an adopted one exists needs a written reason.
  - *What changed:* Adds that adopted means in use, with proof. Adds your rule on naming the tool. Adds that a home-made tool needs a written reason where an adopted one exists.

### Non-functional requirements

- **FEAT-6** (New, Sensed) Every Reviewed requirement has at least one test case of mine that passes on main: a script case by a passing test, a case checked by me by my latest check. One without shows as "not enforced".
- **FEAT-7** (New, Fast) The docs check runs over the whole spec in under `1 minute`. *Set aside 2026-12-09: no check runs this since my two test points.*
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
| FEAT-7 | Time the docs check takes on main. (set aside 2026-12-09) | Under `1 minute` | Not measured yet |
| FEAT-8 | Pages over the requirement limit, plus requirements over the word limit. | 0 | 0 on these five pages. The Fast page holds 8 requirements. |

### Tests

| ID | Test | Checked on |
|---|---|---|
| FEAT-2 | **FEAT-2 case 1** (no case means not checked)<br>Given: a feature page where one requirement has no test case of mine<br>When: before merge<br>Then: when the case status report (cases.py status) runs, that requirement shows as "not checked"<br>Checked by: script<br>Blocking: yes | |
| FEAT-2 | **FEAT-2 case 2** (the loop can't add or change a case)<br>Given: a pull request from the loop that adds, changes or deletes a line in a page's Tests table<br>When: before merge<br>Then: when the quick checks run, they fail and name the changed test case<br>Checked by: script<br>Blocking: yes | |
| FEAT-2 | **FEAT-2 case 3** (the form)<br>Given: a test case on a page that is missing one of its five parts (given, when, then, checked by, blocking), or has them in another order<br>When: before merge<br>Then: when the docs check runs, it fails and names the test case<br>Checked by: script<br>Blocking: yes | |
| FEAT-2 | **FEAT-2 case 4** (only allowed values)<br>Given: a test case whose "When" value is not in .loop/case-runs.tsv, whose "Checked by" value is not in .loop/case-checkers.tsv, or whose "Blocking" value is not in .loop/case-blocking.tsv<br>When: before merge<br>Then: when the docs check runs, it fails and names the test case and the value<br>Checked by: script<br>Blocking: yes | |
| FEAT-2 | **FEAT-2 case 5** (a failure that doesn't block)<br>Given: a test case marked "Blocking: no" whose test fails<br>When: before merge<br>Then: when the quick checks run, they pass and list the test case as a non-blocking failure<br>Checked by: script<br>Blocking: yes | |
| FEAT-2 | **FEAT-2 case 6** (a broken test still blocks)<br>Given: a test case marked "Blocking: no" whose test cannot run (it crashes before its check, or cannot be loaded)<br>When: before merge<br>Then: when the quick checks run, they fail and name the test case<br>Checked by: script<br>Blocking: yes | |
| FEAT-4 | **FEAT-4 case 1** (my review is required)<br>Given: a pull request that changes a spec page, with no approving review from me<br>When: daily on main<br>Then: when a merge is tried, gitHub refuses it<br>Checked by: script<br>Blocking: yes | |
| FEAT-4 | **FEAT-4 case 2** (a new commit needs a new review)<br>Given: a pull request I approved, then one more commit pushed to it<br>When: daily on main<br>Then: when a merge is tried, gitHub refuses the merge<br>Checked by: script<br>Blocking: yes | |
| FEAT-4 | **FEAT-4 case 3** (the loop is the app)<br>Given: a pull request opened by the loop<br>When: before merge<br>Then: when it is listed on GitHub, its author is the loop's app (the login in the repository variable LOOP_APP_LOGIN), never my account<br>Checked by: script<br>Blocking: yes | |
| FEAT-4 | **FEAT-4 case 4** (the enum files are mine)<br>Given: a pull request that adds or changes a value in .loop/case-runs.tsv, .loop/case-checkers.tsv or .loop/case-blocking.tsv, with no approving review from me<br>When: daily on main<br>Then: when a merge is tried, gitHub refuses it<br>Checked by: script<br>Blocking: yes | |
| FEAT-4 | **FEAT-4 case 5** (my approval lets it merge)<br>Given: a pull request that changes a spec page, approved by me on its latest commit<br>When: before merge<br>Then: when i merge it, gitHub allows the merge<br>Checked by: owner<br>Blocking: yes | |
| FEAT-6 | **FEAT-6 case 1** (no test means not enforced)<br>Given: a Reviewed requirement with a test case of mine but no test that carries it out<br>When: before merge<br>Then: when the case status report (cases.py status) runs, the requirement shows as "not enforced"<br>Checked by: script<br>Blocking: yes | |
| FEAT-6 | **FEAT-6 case 2** (an old test doesn't count)<br>Given: a Reviewed requirement whose only passing test carries out no test case of mine<br>When: before merge<br>Then: when the case status report (cases.py status) runs, the requirement shows as "not enforced"<br>Checked by: script<br>Blocking: yes | |

### Settings

| Setting | Value | What it is for |
|---|---|---|
| `page_max_requirements` | 5 | The most functional requirements on one page, and the most non-functional ones. |
| `requirement_max_words` | 100 | The most words in one requirement. |
| `problem_max_lines` | 3 | The most lines in a page's Problem. |
| `docs_check_limit` | 1 minute | The docs check finishes over the whole spec within this. (set aside 2026-12-09) |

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
