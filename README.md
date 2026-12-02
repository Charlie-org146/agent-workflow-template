# agent-workflow-template

<!-- template:begin -->
Built with the [Charlie-org146/agent-workflow-template](https://github.com/Charlie-org146/agent-workflow-template) workflow loop.
<!-- template:end -->

[The wiki](https://github.com/Charlie-org146/agent-workflow-template/wiki/Home) has the features, how to use each one, the settings and what runs by itself. The eight sections below are the project's principles, each with the requirements that enforce it and a flow diagram for each, then every requirement with its complete text by feature; [the Principles page](https://github.com/Charlie-org146/agent-workflow-template/wiki/Principles) has each in full, with its diagram and requirements.

## What this is

Principle 1, Guided · Topic: Delivery · Release: v1.1.0 Milestone: [v1.1.0 dry run](https://github.com/Charlie-org146/agent-workflow-template/milestone/34) ### Problem Two features described the goal round: DEL-19 with the old steps, and a new step-log draft with a different list. There should be one. Nothing recorded each step, so the same problems repeated and nobody could see which step cost most. ### Requirements DEL-19.1 **A goal is one change, in one fixed file format:** title, the task it serves, done lines (each "Given … when … then …"), what it touches, and its release. It's frozen when it starts, and its done lines never change after that. **Metric.** Goals missing a part, or whose done lines changed after the freeze. Target 0. **Test.** Freezing a goal with no task named, or editing a frozen done line, is refused. DEL-19.2 **Every goal runs one list of steps:** freeze, plan, build, quick checks, tests, merge, after the merge, release. Every feature, report and the board use this list, and main changes only through a goal's merge. **Metric.** Places that name a step outside the list, and commits on main from no goal. Target 0. **Test.** A report naming a step not on the list fails the docs check; a direct push to main is refused. DEL-19.3 **Every step is logged:** start, end, minutes, tokens and result. When a step goes wrong (refused, failed, over its time limit or redone), the log says what happened and why, in plain words. **Metric.** Steps with no log entry, and wrong steps with no cause. Target 0. **Test.** After a toy goal merges, its log has one entry per step; a step refused twice shows both refusals quoted with a cause. DEL-19.4 **Each cause gets one suggested fix,** to a tool, a setting or a feature, filed once, linked to its step and grouped with the same cause seen again. Every release shows a per-step summary, worst first. A fix is applied only through the normal routes: a bug fix, or your review if it changes a feature. **Metric.** Repeat causes filed more than once; releases without the step summary. Target 0. **Test.** Two goals hitting the same refusal produce one issue with both linked; the release record lists each step's time and failures. DEL-19.5 **The goal format and the steps are drawn on one page, generated from the code,** so the picture can't drift from what runs. **Metric.** Differences between the drawn steps and the code. Target 0. **Test.** Add a step to the code without regenerating, and the docs check fails. ### Reference adopted [GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue). adapted [trunk-based development](https://trunkbaseddevelopment.com/). adapted [Google SRE: blameless postmortems](https://sre.google/sre-book/postmortem-culture/).

In harness-engineering terms, the loop is the **harness** around the agents: everything except the model. The principles and requirements are its **guides**, which steer the agents before they act. Tests, health, CI, the merge queue and the reviewer are its **sensors**, which check what the agents produced.


## System design

How the loop sits between its owner, its parts and the outside systems it uses; every principle below is judged against it.

![System design, by principle: each spec page in a lane for its principle, with the hand-offs between them](https://github.com/Charlie-org146/agent-workflow-template/blob/main/docs/wiki/system-design-by-principle.svg?raw=true)

![System design, by feature: each spec page in a lane for its part of the loop, with the hand-offs between them](https://github.com/Charlie-org146/agent-workflow-template/blob/main/docs/wiki/system-design-by-feature.svg?raw=true)

## 1. Guided: documentation-driven and standard

The principles and requirements are my guardrails and the only part I write, and each one follows a named industry standard, adopted wherever one can run. The agents implement the code, tests and pages from them, so I never deal with implementation details. Nothing is built that a Reviewed requirement doesn't ask for, and tests come from the requirements.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [DOC-2 Only I write the principles and requirements; the repo copy is the PRD (absorbs DOC-22, DOC-20, INT-7, INT-2)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Documentation) ([DOC-2 flow](docs/wiki/flows/DOC-2.svg)) | Each principle's sentence, its table and every requirement's text are written only by me. An agent may draft and propose; only my own words make it the text, and only my words mark it Reviewed. Goals never edit Reviewed text while building. A change is a dated, approved revision; old revisions are kept and IDs are never reused. The repo copy is the PRD: an outside document may sync into it but never overrides it, and checks read only the repo. | - [GitHub CODEOWNERS with required review](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners): adapted<br>- [OpenGitOps](https://opengitops.dev/): adapted | Documentation (Docs), Integrations (Other) | 0% | 100% (15 of 15) |
| [DEL-19 One change, one goal, one list of steps, every step logged](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-19 flow](docs/wiki/flows/DEL-19.svg)) | A goal is one change, in one fixed file format: title, the task it serves, done lines (each "Given … when … then …"), what it touches, and its release. It's frozen when it starts, and its done lines never change after that. Every goal runs one list of steps: freeze, plan, build, quick checks, tests, merge, after the merge, release. Every feature, report and the board use this list, and main changes only through a goal's merge. Every step is logged: start, end, minutes, tokens and result. When a step goes wrong (refused, failed, over its time limit or redone), the log says what happened and why, in plain words. Each cause gets one suggested fix, to a tool, a setting or a feature, filed once, linked to its step and grouped with the same cause seen again. Every release shows a per-step summary, worst first. A fix is applied only through the normal routes: a bug fix, or your review if it changes a feature. The goal format and the steps are drawn on one page, generated from the code, so the picture can't drift from what runs. | - [GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue): adopted<br>- [trunk-based development](https://trunkbaseddevelopment.com/): adapted<br>- [Google SRE: blameless postmortems](https://sre.google/sre-book/postmortem-culture/): adapted | Delivery (Build loop) | 33% | 100% (6 of 6) |
| [DOC-25 Every page has the same fixed sections, and README and Home match (absorbs DOC-1's page shapes)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Documentation) ([DOC-25 flow](docs/wiki/flows/DOC-25.svg)) | The README and the wiki Home have exactly these sections, in order: What this is, System design, one section per principle, Requirements by feature. Every principle table has the columns shown here, including Adoption and Confidence, and each principle's heading shows both for the whole principle. Health generates the two scores; no one types them. Every wiki page has the sections of its kind. Every requirement row links to its own workflow figure. Generated sections stay current. | - [markdownlint MD043](https://github.com/DavidAnson/markdownlint/blob/v0.33.0/doc/md043.md): adapted<br>- [Diátaxis](https://diataxis.fr/): adapted<br>- [C4 system context diagram](https://en.wikipedia.org/wiki/C4_model): adapted | Documentation (Docs) | 0% | 97% (36 of 37) |
| [DOC-26 Each principle's requirements are dense and fully covering (new)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Documentation) ([DOC-26 flow](docs/wiki/flows/DOC-26.svg)) | A new need is written into an existing requirement before a new one is added. | - [Google re:Work OKR guide, three to five objectives](https://rework.withgoogle.com/guides/set-goals-with-okrs/steps/set-objectives-and-key-results/) (checked at build): adapted | Documentation (Docs) | 0% | not measured: no data yet |
| [DEL-21 Every requirement names what it follows and adopts a standard tool by default, scored (absorbs DOC-24)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-21 flow](docs/wiki/flows/DEL-21.svg)) | Every requirement names a specific tool, standard or production system, links its source, and gives each one a tag: adopted, adapted or own. General guidance is not a reference. A drop-in tool is used as it is; adapted names the design it copies and why. The adoption score is shown per requirement, per principle and overall. The target is 50%, and I set it. Every goal that adds or rewrites a requirement first checks whether a tool can be adopted. A change that lowers the score needs my words. | - [MADR decision records](https://adr.github.io/madr): adapted<br>- [OpenSSF Scorecard](https://github.com/ossf/scorecard): adapted | Delivery (Build loop), Documentation (Docs), Health (Quality) | 0% | 100% (1 of 1) |
| [DEL-23 Tasks: a brief I write once and freeze, run as goals](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-23 flow](docs/wiki/flows/DEL-23.svg)) | A task starts from a short brief I write: its name, the feature it serves, what it's for in my words, and its done-when lines. My typed word freezes it, and a frozen brief can't be edited. A change means a new task that replaces it. I can add a task at any time. It goes on one task list with its name, state (queued, running, waiting, done or replaced), the goals it produced and its ETA. A task doesn't need a release to exist. Tasks are independent of each other. A task that needs another one finished names it, and doesn't start before that one is done. Two tasks that touch the same files can both build; the second merges up before its tests. A task runs as one or more goals, using the goal loop (DEL-19). It's done when every done-when line in its brief is met and all its goals have merged. The board shows each task by name, with its goals under it. | - [Shape Up: the pitch](https://basecamp.com/shapeup): adapted | Delivery (Build loop) | 0% | not measured: no data yet |
| [DOC-27 The new standard: every feature is one unit you can review](https://github.com/Charlie-org146/agent-workflow-template/wiki/Documentation) ([DOC-27 flow](docs/wiki/flows/DOC-27.svg)) | **Promise.** Every feature is small enough to understand, shows how you'd know it works, and is marked Reviewed only by your own typed words. | - [ISO/IEC/IEEE 29148, characteristics of a requirement](https://www.iso.org/standard/72089.html): adapted<br>- [GitHub code owners and required reviews](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners): adapted | Documentation (Docs) | 0% | not measured: no data yet |
| [DOC-28 Releases: a frozen release brief picks the tasks for a cut](https://github.com/Charlie-org146/agent-workflow-template/wiki/Documentation) ([DOC-28 flow](docs/wiki/flows/DOC-28.svg)) | Three kinds of release, each with one job. A major is a clean-up (no open issues, an empty known-red list, health green). A minor adds what its brief names. A patch fixes bugs only. Version numbers follow the kind. *As today's DOC-28.1.* Before a major or minor, I write a release brief and freeze it. It names the tasks in the cut, in order, plus what it's about and what "done" means. A frozen brief can't be edited. A release contains exactly the tasks its brief names. A task that adds a feature merges to main only once a frozen release brief names it. Until then it builds and waits, ready. A bug-fix task merges at any time and ships as a patch. The cut happens when every task in the brief is done, in the brief's order, and the gate for its kind passes. The tag records the tasks it contains. The brief stays as the release's record: what shipped, and each task's result. | - [Semantic Versioning 2.0.0](https://semver.org/): adopted<br>- [Shape Up: the betting table](https://basecamp.com/shapeup): adapted | Documentation (Docs) | 50% | not measured: no data yet |

Adoption: 10% (the average of this principle's rows).

**How it works:** I write or approve the text and nothing else can change it. A goal must name a Reviewed requirement and its step of the loop, or the freeze refuses it. The docs check runs on every pull request and fails wrong sections, a row with no figure, or scores that differ from health's latest run.

## 2. Sensed: enforced, verified and honest

Every principle and requirement is enforced by the loop's own machinery, and everything the loop says is verified. Tests, health, CI, the merge queue, the routines and a fresh-context reviewer check each one. Every claim carries its evidence and clock time. Every ETA is a commitment, and a miss stays recorded with its cause. Whatever falls short becomes tracked work until it is fixed.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [REG-4 Every requirement has its tests, written and run one way, with honest results (absorbs REG-1, REG-9 and their folded rows)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Regression) ([REG-4 flow](docs/wiki/flows/REG-4.svg)) | Every Reviewed requirement, whole flow and fixed issue has its kind of test: requirement, flow or defect. A requirement with no passing test shows "not enforced". One format, and one command runs them everywhere. **The table has one row per test script and requirement**; a row runs every case of its script for that requirement. A test counts as proven only after it was seen failing. A flaky test is marked, never silently retried. A fix leaves a defect test behind. Coverage comes from main's full run and never drops silently. **No test stays parked:** a known-red row needs an open issue and a fix goal, and a major release needs the known list empty. | - [Gherkin](https://docs.cucumber.io/gherkin/): adapted<br>- [Nx `affected`](https://nx.dev/ci/features/affected): adapted<br>- [Google flaky-test handling](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html); pytest `xfail(strict=True)`: adapted | Regression (Quality), Documentation (Docs) | 0% | 100% (49 of 49) |
| [HLT-2 Health checks every rule, every principle and every page (absorbs HLT-1, DOC-13, HLT-3, HLT-6, GRD-9, HLT-13, GRD-1, DOC-1's checks)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Health) ([HLT-2 flow](docs/wiki/flows/HLT-2.svg)) | Health is deterministic and read-only: twelve fixed rule groups, each rule proven able to fire, one report with a verdict per principle; what it couldn't read is never shown green. It checks each page's template, each principle's row count, every requirement's reference and tag, and every claim, ETA and correction. The scheduled health routine computes the Adoption and Confidence scores, and the docs render writes them into the tables. A fresh-context reviewer is a gate, not a report: it checks the live operation on a fixed cadence, every plan before build, and every report that claims done. **Release rules run before merge when they are fast:** every release rule that can be checked from the files alone (file count, sizes, disclosure) also runs in the pull request check, only while it keeps every merge within the 3-minute target. | - [OpenSSF Scorecard](https://github.com/ossf/scorecard): adapted<br>- [Open Policy Agent](https://cncf.io/announcements/2021/02/04/cloud-native-computing-foundation-announces-open-policy-agent-graduation/): adapted<br>- [IEEE 1012 independent verification](https://standards.ieee.org/ieee/1012/7324): adapted; [GitHub required status checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches): adopted | Health (Quality), Documentation (Docs), Guardrails (Quality), Operation (Build loop) | 33% | 100% (32 of 32) |
| [HLT-4 Every finding is one tracked issue until settled (absorbs REG-5, DEL-14, HLT-5, HLT-8, HLT-9, HLT-10, HLT-12)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Health) ([HLT-4 flow](docs/wiki/flows/HLT-4.svg)) | Each finding, failing test and unfixed goal finding is one evidenced issue on its feature's Backlog milestone, triaged with my words and planned into goals. A wrong statement, a missed ETA or a skipped gate is a finding too: corrected where it was made, logged with what was said, what was true, the cause and the action. Health counts them. | - [GitHub Issues and milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones): adopted<br>- [Google SRE postmortem action items](https://research.google/pubs/pub45906/): adopted | Health (Quality), Regression (Quality), Delivery (Build loop) | 100% | 100% (24 of 24) |
| [DEL-1 One sentence runs unattended to a release, and a major ships only through the gate (absorbs DEL-4, REL-9 to REL-11, REL-14, REL-3 and its folded rows)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-1 flow](docs/wiki/flows/DEL-1.svg)) | A sentence and its done lines run unattended to a recorded pull request and a release made from a tag. A merge is refused only for the goal's own findings, never left half done. A major exists only after the gate: milestone closed, full suite run, health green, everything Reviewed. Promotion and revert need the operation session and my words. | - [GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), [tag release workflow](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository), [Semantic Versioning](https://semver.org/): adopted<br>- [SonarQube quality gates](https://docs.sonarsource.com/sonarqube-server/2025.4/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates): adapted<br>- the sentence-to-PR pipeline: own | Delivery (Build loop), Release (Other) | 33% | 100% (39 of 39) |
| [AUT-1 Routines run on schedule, by runbook (absorbs AUT-2, AUT-3, DOC-16)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Automation) ([AUT-1 flow](docs/wiki/flows/AUT-1.svg)) | Health and regression run on schedule wherever they can run fully. They report where they ran and what they skipped, catch up missed runs, and follow runbooks. | - [GitHub Actions `schedule`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows): adopted<br>- [Google SRE on-call playbooks](https://sre.google/workbook/on-call/): adapted | Automation (Operations), Documentation (Docs) | 50% | 100% (12 of 12) |

Adoption: 43% (the average of this principle's rows).

**How it works:** every pull request runs its affected tests in CI. The merge queue runs a fixed smoke on the merged result before main moves; it took 11 seconds on its first run at 03:17 (the Mac's reading). Health runs on schedule and before every release, opens one issue per finding, and writes the scores. The reviewer runs every 15 minutes and on every plan and done claim.

## 3. Fast

Every change runs on one clock from my ask to main, and every step keeps a time limit set in settings.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [DEL-17 Fast end to end: every step has a time limit, and lead time is measured per step](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-17 flow](docs/wiki/flows/DEL-17.svg)) | Every step on DEL-19's list has a time limit in settings, with template defaults, and a repo may change them. The checks themselves (health, the docs check, the board) also have limits. Lead time is measured per step and per goal, from my ask to main, and shown on the board. A step over its limit shows as missed with its cause, and the next step starts at once; no step waits silently. Every ETA is a commitment: who made it, when and on what basis, and a passed one shows as missed. ETAs come from measured history, not guesses. No release while main is known broken. Merges go on; the first push after main is green again releases everything since. | - [DORA four keys](https://dora.dev/guides/dora-metrics-four-keys/): adapted<br>- [Google SRE: service level objectives](https://sre.google/sre-book/service-level-objectives/): adapted | Delivery (Build loop) | 0% | 100% (26 of 26) |
| [DEL-22 Fast plans: a goal's plan is ready in a set time and never stalls on a tool fault](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-22 flow](docs/wiki/flows/DEL-22.svg)) | Every goal gets one plan level, by fixed rules. When a goal is frozen, the tool gives it a level from one list of levels, using rules it can check on its own, for example how many files it touches and whether it changes what a feature promises. The level and the rule that chose it are recorded, and the board shows them. Each level's needs and time limit are settings. For each level, a setting says what its plan must include and how long it may take. The template ships default values, and a repo may change them in its settings. Past its limit, the plan step says so and the board shows it as missed with its cause. A plan's reviews run side by side, and the plan is ready when the slowest finishes. A tool fault never stops a goal. When the planning tool refuses for a reason that isn't the goal's own (a record it can't read, an old file that's gone), the step takes the tool's own fallback at once. It quotes the refusal word for word in the goal's record and opens one issue. No one has to start a session or type words. The guard itself is never bypassed or changed. The fallback is the route the tool offers, and you approve it once in the release's brief. Each plan records the minutes and tokens of every review it ran. The board shows them, and a review past twice its usual is flagged. | - [DORA four keys, lead time for changes](https://dora.dev/guides/dora-metrics-four-keys/): adapted<br>- [Circuit breaker (Martin Fowler)](https://martinfowler.com/bliki/CircuitBreaker.html): adapted | Delivery (Build loop) | 0% | not measured: no data yet |
| [DEL-25 Fast build and checks: quick checks before every push, no local test lane](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-25 flow](docs/wiki/flows/DEL-25.svg)) | Quick checks run before every push through the standard pre-commit framework: lint, the docs check and the private-name scan. The quick checks finish within their limit, default 1 minute. No full test lane runs on the machine. Tests run on GitHub (DEL-26). A machine runs a lane only when GitHub is unavailable. Generated files are made the same way every time and checked, never rewritten at PR time, so opening a PR never changes the version that was tested. | - [pre-commit](https://pre-commit.com/): adopted<br>- [trunk-based development](https://trunkbaseddevelopment.com/): adapted | Delivery (Build loop) | 50% | not measured: no data yet |
| [DEL-26 Fast tests: on GitHub, in parallel, only what the change reaches, results reused](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-26 flow](docs/wiki/flows/DEL-26.svg)) | Tests run as parallel jobs on GitHub, split so each job finishes within its limit. A PR runs only the tests its change reaches, chosen by the standard affected-test method, and never fewer than that. Results for unchanged inputs are reused from the cache, never re-run. A test cut for time, or not run, fails the checks and names the test and its time. Green means every chosen test ran and passed. Nothing private goes to GitHub: no private-name list and no secrets; CI uses the empty list. | - [GitHub Actions matrix jobs](https://docs.github.com/en/actions/using-jobs/using-a-matrix-for-your-jobs): adopted<br>- [actions/cache](https://github.com/actions/cache): adopted<br>- [test impact analysis](https://martinfowler.com/articles/rise-test-impact-analysis.html): adapted | Delivery (Build loop) | 67% | 75% (3 of 4) |
| [DEL-27 Fast merge: the full tests run once, on the merged result, through the merge queue](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-27 flow](docs/wiki/flows/DEL-27.svg)) | A PR opens within its limit, default 1 minute, and any number of goals can open PRs at once. A green PR enters the merge queue at once, and the queue tests several PRs together on the merged result. The full test set never blocks a merge; the PR runs the quick set and the tests its change reaches, and only those block. The full set runs on main after merges, and a red full run opens one issue. From green to main within its limit, default 10 minutes, and a merge never makes another ready PR re-test. | - [GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue): adopted | Delivery (Build loop) | 100% | not measured: no data yet |

Adoption: 43% (the average of this principle's rows).

**How it works:** the merge queue enforces "ready to main" today: four merges tonight took between 50 seconds and 2 min 39 s. The 5-minute CI is being built now. Health prints each step's time and tokens for the last 20 changes and fails a step over its limit.

## 4. Cheap

Every step, task and release has a token budget from its measured usual, and I can see what each one cost.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [DEL-28 Every step has a token budget](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-28 flow](docs/wiki/flows/DEL-28.svg)) | **Tokens:** each step has a budget from its measured usual; past twice that it is flagged; waiting is done in a script. [DEL-28] | - not named yet: planned | - | 0% | not measured: no data yet |

Adoption: 0% (the average of this principle's rows).

**How it works:** the merge queue enforces "ready to main" today: four merges tonight took between 50 seconds and 2 min 39 s. The 5-minute CI is being built now. Health prints each step's time and tokens for the last 20 changes and fails a step over its limit.

## 5. Small

Nothing in our rules caps the size of a script, page or test table; the marketplace's own package rules still apply, and a change is never hidden by reformatting.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [GRD-20 Our rules set no size limits; the marketplace's package rules still apply (absorbs HLT-11)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Guardrails) ([GRD-20 flow](docs/wiki/flows/GRD-20.svg)) | The marketplace's package rules stay as they are: 200 files, 5,000,000 bytes and 20 KB per packaged script. Reformatting a whole file only to hide a change is refused. | - [Agensi packaging rules](https://www.agensi.io): adopted<br>- [ESLint `max-lines`](https://eslint.org/docs/rules/max-lines): adapted | Guardrails (Quality), Health (Quality) | 50% | 100% (2 of 2) |

Adoption: 50% (the average of this principle's rows).

**How it works:** the merge queue enforces "ready to main" today: four merges tonight took between 50 seconds and 2 min 39 s. The 5-minute CI is being built now. Health prints each step's time and tokens for the last 20 changes and fails a step over its limit.

## 6. Private and guarded

No private name, path, address or key leaves the machine, and automation gets only the access it needs.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [DEL-9 Nothing private is committed, shipped or copied (absorbs GRD-3, AUT-6, MCH-9)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-9 flow](docs/wiki/flows/DEL-9.svg)) | Every commit, push and pull request passes the scoped private-name scan. Private files, the mail address and keys stay local and are never copied. | - [gitleaks](https://github.com/gitleaks/gitleaks): adopted<br>- [GitHub push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection): adopted<br>- [GitGuardian](https://www.gitguardian.com/) on the organization: adopted | Delivery (Build loop), Guardrails (Quality), Automation (Operations), Machines (Operations) | 100% | 100% (11 of 11) |
| [GRD-4 Every session and automation gets least access (absorbs OPS-7, AUT-9, MCH-11, MCH-6)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Guardrails) ([GRD-4 flow](docs/wiki/flows/GRD-4.svg)) | A worker touches only its own goal's state and cannot widen its files or budget, or resume itself. Check-ins never edit, commit or push. Each routine declares allow and deny rules and keeps its prompt locally. | - [GitHub Actions `permissions`](https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/controlling-permissions-for-github_token): adopted<br>- [NIST SP 800-53 AC-6](https://csrc.nist.gov/CSRC/media/Projects/risk-management/800-53%20Downloads/800-53r5/SP_800-53_v5_1-derived-OSCAL.pdf), [Kubernetes RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/): adapted | Guardrails (Quality), Operation (Build loop), Automation (Operations), Machines (Operations) | 50% | 100% (14 of 14) |
| [GRD-5 Nothing is written outside without explicit say (absorbs INT-4)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Guardrails) ([GRD-5 flow](docs/wiki/flows/GRD-5.svg)) | GitHub writes preview by default and need `--live`. Integrations read by default and write only behind a switch and an accepted delta. I attach connectors myself. | - [GitHub environments with required reviewers](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments): adapted | Guardrails (Quality), Integrations (Other) | 0% | 100% (5 of 5) |
| [GRD-6 Base branch and hooks cannot be bypassed (absorbs GRD-16)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Guardrails) ([GRD-6 flow](docs/wiki/flows/GRD-6.svg)) | The base branch refuses direct and force pushes and merges only through the merge queue on required checks, with no bypass. Hook-skipping commits are refused and flagged. | - [GitHub rulesets with merge queue and required checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets): adopted<br>- [pre-commit](https://pre-commit.com/): adopted | Guardrails (Quality) | 100% | 100% (1 of 1) |

Adoption: 62% (the average of this principle's rows).

**How it works:** GitHub enforces these, not our code. The ruleset "Main" refuses direct pushes, and GitGuardian and push protection scan every push. The private-name scan runs in the pre-commit hook and in CI.

## 7. Reproducible, portable and adoptable

The same inputs give the same result on any machine, in any repo and on any agent. Any repo adopts the template cleanly, plugs into other systems through adapters, and survives a failure without losing work.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [SET-10 One versioned package; every agent runs one loop (absorbs DEL-16, SET-3)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Setup) ([SET-10 flow](docs/wiki/flows/SET-10.svg)) | One versioned skills package works out of the box in Claude Code and Codex. Steps map to agents, with a warned fallback and recorded tokens. A private setting maps each step and goal size to an agent profile. | - [Semantic Versioning 2.0.0](https://semver.org/): adopted<br>- [Agent Skills format](https://agentskills.io/): adopted | Setup (Operations), Delivery (Build loop) | 100% | 100% (10 of 10) |
| [MCH-1 Any machine sets up identically, and work moves between them safely (absorbs MCH-2, MCH-10, MCH-7, DEL-12, GRD-18, MCH-4, MCH-8, OPS-15, DEL-7, MCH-3)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Machines) ([MCH-1 flow](docs/wiki/flows/MCH-1.svg)) | A fresh clone, the checklist, a dry run and an apply reach a working operation session on a Mac or on Windows. Each goal has one owning machine; handover and adoption move it safely. Failed steps retry three times and then stop with a reason; crashed goals resume. Backup and restore move state, never secrets. **A restart loses nothing:** committed and in-progress work survives, each machine's timers, sessions and folder trust come back on their own, and the only step left to me is reopening the app. **Cloud sessions** add capacity for read-only and test work, and never push (DEL-9). | - [Dev Containers](https://containers.dev/implementors/spec): adapted<br>- [chezmoi](https://github.com/twpayne/chezmoi): adapted<br>- [Kubernetes Lease](https://kubernetes.io/docs/concepts/architecture/leases/): adapted<br>- [Temporal durable execution](https://temporal.io/in-use.md): adapted; macOS launchd; Claude Code cloud sessions: adopted | Machines (Operations), Delivery (Build loop), Guardrails (Quality), Operation (Build loop) | 25% | 100% (33 of 33) |
| [SET-1 Any repo adopts the template, stays current, and is proven by replay (absorbs SET-4, SET-6 and their folded rows)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Setup) ([SET-1 flow](docs/wiki/flows/SET-1.svg)) | One safe, idempotent command adopts any repo byte for byte. Adopted repos hold only their own data, record their template version, take updates, flag lag, and send fixes upstream. Adoption is proven by a step-by-step replay against the golden result. | - [Copier](https://copier.readthedocs.io/): adapted<br>- [GitHub template repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template): adapted<br>- [Renovate](https://docs.renovatebot.com): adapted<br>- [Jest snapshots](https://jestjs.io/docs/snapshot-testing): adapted | Setup (Operations), Guardrails (Quality) | 0% | 100% (21 of 21) |
| [SET-2 Layered settings and a generated entry page (absorbs SET-5)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Setup) ([SET-2 flow](docs/wiki/flows/SET-2.svg)) | Settings come in layers (template, repo, private), each with a default and an explanation. Every repo has one entry page generated from committed settings only, and two pull requests that each change a setting do not conflict in it. | - [Twelve-Factor App, factor III Config](https://12factor.net/config): adapted | Setup (Operations) | 0% | 100% (8 of 8) |
| [INT-1 Every integration is a declared, visible adapter (absorbs INT-6, INT-5)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Integrations) ([INT-1 flow](docs/wiki/flows/INT-1.svg)) | Outside systems are opt-in integrations in one registry, added as adapters without changes to the loop's code, with state and deltas shown and counted. | - [Model Context Protocol](https://modelcontextprotocol.io/specification): adopted | Integrations (Other) | 100% | not measured: no data yet |
| [OPS-16 Every ready goal starts within capacity limits](https://github.com/Charlie-org146/agent-workflow-template/wiki/Operation) ([OPS-16 flow](docs/wiki/flows/OPS-16.svg)) | Every ready goal gets its own worker at once unless a capacity limit holds it. The memory floor is measured per machine. **Memory is guarded on every machine by set limits.** At most one live session per 2 GB of memory, counting the operation sessions (8 on a 16 GB machine). A new worker starts only while the system's free-memory figure is at least 25% and swap use is under 80% of its current size. Below 20% free, or at 85% swap, idle sessions are archived and nothing new starts. Below 10% free, or at 95% swap, the lowest-priority building goal is paused: its work is committed, not pushed, and it restarts when memory recovers. Each reading is the lower of two taken a minute apart, so one swing does not trigger. Every STATUS reports the free figure, swap and live sessions, and health fails a machine that crossed a limit with no action recorded. | - [Kubernetes ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/): adapted<br>- [Kanban WIP limits](https://www.atlassian.com/agile/kanban/wip-limits): adapted | Operation (Build loop), Guardrails (Quality) | 0% | 100% (9 of 9) |

Adoption: 38% (the average of this principle's rows).

**How it works:** the package is one versioned zip that update.py installs the same way on any machine. Adoption is one command, proven by the replay tests in CI.

## 8. Autonomous and human-friendly

It runs by itself across machines and stops for me only when a decision is truly mine. At any moment I can see where everything stands, on one board and in one check-in layout, in plain words that read on a phone. When it needs me, it asks one clear question with a recommendation.

| Requirement | Summary | Follows | Feature | Adoption | Confidence |
|---|---|---|---|---|---|
| [DEL-3 It stops only for decisions that are mine, and asks them clearly (absorbs OPS-11, OPS-18, REL-12, AUT-10)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Delivery) ([DEL-3 flow](docs/wiki/flows/DEL-3.svg)) | My decisions wait for me or are auto-approved where allowed. Full auto applies everything except the safety classes. Merges wait only on gates I set. Every question to me is one decision in plain words, with a recommendation, the exact words or button that answers it, and what happens if I don't answer. Questions are numbered and never asked twice. What was decided for me is listed. | - [GitHub auto-merge with required checks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/automatically-merging-a-pull-request): adopted<br>- [GitHub environments required reviewers](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments): adapted | Delivery (Build loop), Operation (Build loop), Release (Other), Automation (Operations) | 50% | 100% (11 of 11) |
| [CHK-1 One live board and one check-in layout show where everything stands (absorbs CHK-2, CHK-5, CHK-6, MCH-5, CHK-3, CHK-9, AUT-4)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Check-in-and-board) ([CHK-1 flow](docs/wiki/flows/CHK-1.svg)) | **The board** has these sections, in order, each collapsible: Your move (only my items); Red team (bottlenecks now, planning suggestions with taken or why not, the biggest risk, a verdict per principle); Release goals (short: one line, one bar, an ETA, at most five steps, each step with its own progress bar and ETA, and whose ETA it is); Merge queue (a card per pull request in columns: Building, PR checks, In the queue, Merged today, Held, read from GitHub); Task queue (every open task by expected time on main, with a state and whose ETA it is); Workers; Shipped. **Every item is a card;** no tables and no plain lists. **The check-in** follows the same order and opens with what slipped; a hook blocks a check-in reply in any other layout. Text is plain and reads on a phone. Every claim carries what it was read from and its clock time. One email stream, which I answer by reply. | - [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/customizing-views-in-your-project/changing-the-layout-of-a-view): own<br>- [PagerDuty](https://support.pagerduty.com/docs/sms-notifications): own | Check in and board (Build loop), Machines (Operations), Automation (Operations) | 0% | 100% (43 of 43) |
| [OPS-1 One operation session governs the loop for me (absorbs OPS-2, OPS-6, OPS-8, OPS-10, OPS-23, CHK-7)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Operation) ([OPS-1 flow](docs/wiki/flows/OPS-1.svg)) | **Layers:** top, one session per machine, workers; top only governs. **Relay:** my words go to the machines word for word, on fixed message forms; a machine's message is never my approval. **Full auto:** top decides process choices and numbers each decision; the safety classes wait for my typed words. **Red team:** every 15 minutes a fresh reviewer reports the bottlenecks, planning suggestions and the biggest risk; top verifies each, changes the plan or writes why not, and shows it all on the board. **Active:** top acts at once on a green pull request left unmerged, a stuck head, an idle worker or a stale STATUS. **Delays and platform limits:** every wait has a named cause and an owner. No platform limit ever leaves the loop waiting for my typing: each one, such as a session's message cap or a new session that only my typing can start, is counted before it is reached, and the loop works inside it by design (fewer and batched messages, events-only reports, archived sessions woken instead of new ones), never by routing around it through another session; if a limit would still need me, it says so early enough that it is never reached while I am away. **Setup:** one command starts it from files in the repo, the same way on any machine. **Machine log:** Every machine session writes one line to its machine log each minute and at every event: the time from the clock, free memory, swap, CPU load, live sessions and what each runs, app messages used since my last message, and the goals building with their step. The operation session schedules from this log, not from memory or guesses. It decides which machine takes a goal, how many run at once, when to wake or archive a session, and when to pause one. Each decision cites the log line it used. The board shows each machine's latest line, and health fails a machine whose log is more than 5 minutes old. | - [Kubernetes controller reconcile loop](https://kubernetes.io/docs/concepts/architecture/controller/): adapted<br>- [Google SRE incident command](https://sre.google/sre-book/managing-incidents/): adapted | Operation (Build loop), Check in and board (Build loop) | 0% | 100% (28 of 28) |
| [AUT-5 Routines and publishing stay under my control (absorbs DOC-11)](https://github.com/Charlie-org146/agent-workflow-template/wiki/Automation) ([AUT-5 flow](docs/wiki/flows/AUT-5.svg)) | Each routine turns off or reschedules with one setting and writes nothing without secrets. Publishing never deletes or overwrites pages it didn't write, and it can be undone. | - [GitHub environments with required reviewers](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments): own | Automation (Operations), Documentation (Docs) | 0% | 75% (3 of 4) |

Adoption: 12% (the average of this principle's rows).

**How it works:** the operation session reads every machine each check-in and posts the board. Questions reach me only for the safety classes and for overrides of my own requirements. Everything else is decided, logged and listed.

## Requirements by feature

Every requirement with its complete text, grouped by the spec page that holds it (read from each spec page); the old feature pages are pointer pages and the requirement IDs on them moved here.

### Principle 6 Private and guarded

#### Least access

[How to use Machines](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Machines)

| Requirement | Complete text |
|---|---|
| [ACCS-1 The loop works on GitHub as its own GitHub App, never as me, with only the access it needs](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ACCS) | The loop works on GitHub as its own GitHub App, never as me, with only the access it needs: code, pull requests, issues and the project, and nothing in the repo's settings. |
| [ACCS-2 Every GitHub Actions workflow declares its permissions, and none asks for more than its jo](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ACCS) | Every GitHub Actions workflow declares its permissions, and none asks for more than its job needs. |
| [ACCS-3 A worker touches only its own goal's branch and state](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ACCS) | A worker touches only its own goal's branch and state. It can't widen its files or its budget, and it can't resume itself. |
| [ACCS-4 A check-in never edits, commits or pushes](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ACCS) | A check-in never edits, commits or pushes. Each routine declares what it may and may not do, and keeps its prompt on the machine. |
| [ACCS-5 Nothing is written outside without my say](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ACCS) | Nothing is written outside without my say. A hand tool that writes to GitHub previews by default, and writes only when it's run live. |

#### Guards

[How to use Guardrails](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Guardrails)

| Requirement | Complete text |
|---|---|
| [GUARD-1 A GitHub ruleset refuses direct pushes, force pushes and deletion on main and on productio](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GUARD) | A GitHub ruleset refuses direct pushes, force pushes and deletion on main and on production. Merges to main go only through the merge queue, and only the release workflow changes production. No one has a bypass. |
| [GUARD-2 I'm the code owner of the guards: the workflows, the hooks' settings and the code owners f](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GUARD) | I'm the code owner of the guards: the workflows, the hooks' settings and the code owners file. A pull request that changes one merges only after I approve it. |
| [GUARD-3 A commit that skips the hooks is caught: the same checks run again in GitHub Actions on th](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GUARD) | A commit that skips the hooks is caught: the same checks run again in GitHub Actions on the pull request, and the skip is flagged. |
| [GUARD-4 Health reads every guard every `4 hours` and fails when one is off: the rulesets, secret s](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GUARD) | Health reads every guard every `4 hours` and fails when one is off: the rulesets, secret scanning, push protection, the code owners file and the app's access. The OpenSSF Scorecard action scores them. |

#### Safety classes

[How to use Monitoring](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Monitoring)

| Requirement | Complete text |
|---|---|
| [SAFE-1 The safety classes are one fixed list: money, and deleting what can't be restored.](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SAFE) | The safety classes are one fixed list: money, and deleting what can't be restored. |
| [SAFE-2 A goal that meets a safety class stops and waits for my word, whatever its size](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SAFE) | A goal that meets a safety class stops and waits for my word, whatever its size. My word is my own approval on GitHub, never a relayed message. |
| [SAFE-3 No setting, size or light form removes a safety class](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SAFE) | No setting, size or light form removes a safety class. A change to the list is a pull request I approve. |

#### Private-name scan

[How to use Setup](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Setup)

| Requirement | Complete text |
|---|---|
| [SCAN-1 The private-name scan covers everything that leaves the machine, from any session: every c](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SCAN) | The private-name scan covers everything that leaves the machine, from any session: every commit, push, pull request, issue and comment. |
| [SCAN-2 The scan runs as gitleaks rules](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SCAN) | The scan runs as gitleaks rules. The list of private names is a file on the machine that is never committed, and GitHub Actions runs with an empty list. |
| [SCAN-3 Private files, the mail address and keys stay on the machine and are never copied](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SCAN) | Private files, the mail address and keys stay on the machine and are never copied. A backup and a release package hold none of them. |
| [SCAN-4 A refusal by the scan never repeats the private text it found](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SCAN) | A refusal by the scan never repeats the private text it found. It names the file and the line. |

### Principle 7 Reproducible, portable and adoptable

#### Adapters

[How to use Integrations](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Integrations)

| Requirement | Complete text |
|---|---|
| [ADAPT-1 Every outside system is an opt-in adapter in one registry, added without changing the loop](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADAPT) | Every outside system is an opt-in adapter in one registry, added without changing the loop's code. |
| [ADAPT-2 An adapter connects through the Model Context Protocol where a server exists, and I attach](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADAPT) | An adapter connects through the Model Context Protocol where a server exists, and I attach each connector myself. |
| [ADAPT-3 An adapter reads by default](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADAPT) | An adapter reads by default. It shows its state and what it would change, and it writes only behind a switch I turn on, with each change counted. |

#### Adoption

[How to use Setup](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Setup)

| Requirement | Complete text |
|---|---|
| [ADOPT-1 Any repo adopts the template with one safe command, run through Copier](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADOPT) | Any repo adopts the template with one safe command, run through Copier. A second run changes nothing. |
| [ADOPT-2 An adopted repo holds only its own data and records its template version](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADOPT) | An adopted repo holds only its own data and records its template version. A file the template owns can't be edited there: the change goes to the template as a pull request. |
| [ADOPT-3 Renovate opens one pull request for each new template release, naming the old and new vers](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADOPT) | Renovate opens one pull request for each new template release, naming the old and new versions. A green minor update merges by itself, and a major waits for me. |
| [ADOPT-4 An adopting repo further behind the template than `1 minor version` fails its health as be](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADOPT) | An adopting repo further behind the template than `1 minor version` fails its health as behind the template. |
| [ADOPT-5 An update pull request opens in an adopting repo within `1 hour` of a template release](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ADOPT) | An update pull request opens in an adopting repo within `1 hour` of a template release. |

#### Settings

[How to use Setup](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Setup)

| Requirement | Complete text |
|---|---|
| [CNFG-1 Settings come in layers: the template's defaults, the repo's file and a private file on th](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CNFG) | Settings come in layers: the template's defaults, the repo's file and a private file on the machine. A later layer overrides an earlier one, and a private setting never appears in a commit. |
| [CNFG-2 One JSON Schema gives every setting its name, type, default and one line on what it's for](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CNFG) | One JSON Schema gives every setting its name, type, default and one line on what it's for. A quick check refuses a setting the schema doesn't know, and code never holds a default of its own. |
| [CNFG-3 One entry page is generated from the committed settings, and two pull requests that each c](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CNFG) | One entry page is generated from the committed settings, and two pull requests that each change a setting don't conflict in it. |
| [CNFG-4 A limit or a budget is `2` times the usual of the last `20` runs of its kind, never above ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CNFG) | A limit or a budget is `2` times the usual of the last `20` runs of its kind, never above its ceiling. "Most" is one setting, `9 in 10`, wherever a requirement sets a share. |

#### Machines

[How to use Machines](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Machines)

| Requirement | Complete text |
|---|---|
| [MACH-1 Any machine sets up the same way: a fresh clone, the checklist, a dry run and an apply rea](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MACH) | Any machine sets up the same way: a fresh clone, the checklist, a dry run and an apply reach a working operation session, on a Mac or on Windows. |
| [MACH-2 Each goal has one owning machine, shown as a label on its GitHub issue](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MACH) | Each goal has one owning machine, shown as a label on its GitHub issue. A handover moves it safely, and no goal ever has two. |
| [MACH-3 A restart loses nothing](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MACH) | A restart loses nothing. Committed and in-progress work survives, and each machine's timers, sessions and folder trust come back by themselves, so the only step left to me is reopening the app. |
| [MACH-4 A failed step retries `3` times, then stops with its reason](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MACH) | A failed step retries `3` times, then stops with its reason. Backup and restore move state, never secrets. Cloud sessions add capacity for read-only and test work, and never push. |
| [MACH-5 A machine never runs out of memory because of the loop](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MACH) | A machine never runs out of memory because of the loop. New work starts only inside the start line (`25% free and swap under 80%`). Past the archive line, idle sessions are archived and nothing new starts. Past the pause line, the lowest-priority goal is paused with its work committed. |
| [MACH-6 Every ready goal gets its own worker at once, unless a capacity limit holds it, and the bo](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MACH) | Every ready goal gets its own worker at once, unless a capacity limit holds it, and the board names the limit. |

#### Package

[How to use Setup](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Setup)

| Requirement | Complete text |
|---|---|
| [PACK-1 The loop ships as one versioned package of skills in the Agent Skills format, built by the](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PACK) | The loop ships as one versioned package of skills in the Agent Skills format, built by the release workflow and attached to each GitHub Release. |
| [PACK-2 The package works out of the box in each supported agent, Claude Code and Codex, and every](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PACK) | The package works out of the box in each supported agent, Claude Code and Codex, and every agent runs the same steps, checks and records. |
| [PACK-3 A machine in an adopting repo installs only a version that is on production](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PACK) | A machine in an adopting repo installs only a version that is on production. The template's own machine runs main. Each says which version it runs. |
| [PACK-4 The same inputs give the same result on any machine: replaying a recorded toy goal on a se](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PACK) | The same inputs give the same result on any machine: replaying a recorded toy goal on a second machine matches the golden result. |

### Principle 8 Autonomous and human-friendly

#### Questions

[How to use Delivery](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Delivery)

| Requirement | Complete text |
|---|---|
| [ASK-1 My decisions wait for me](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ASK) | My decisions wait for me. Everything else the loop decides by itself, numbers and lists for me, and a merge waits only on a gate I set. |
| [ASK-2 Every question to me is one decision in plain words, with a recommendation, the exact word](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ASK) | Every question to me is one decision in plain words, with a recommendation, the exact words or button that answers it, and what happens if I don't answer. |
| [ASK-3 Questions are numbered and never asked twice](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ASK) | Questions are numbered and never asked twice. |
| [ASK-4 Each question is an item assigned to me on GitHub, so the board lists it first, under Your](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ASK) | Each question is an item assigned to me on GitHub, so the board lists it first, under Your move, until I answer. |
| [ASK-5 No question asks me about a file, a tool, a flag or a setting](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-ASK) | No question asks me about a file, a tool, a flag or a setting. |

#### Board and check-in

[How to use Check in and board](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Check-in-and-board)

| Requirement | Complete text |
|---|---|
| [BOARD-1 One board, a private GitHub Project, shows where everything stands, in these sections and ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BOARD) | One board, a private GitHub Project, shows where everything stands, in these sections and this order: Your move, Red team, Release goals, Merge queue, Task queue, Workers, Shipped. |
| [BOARD-2 Every item is a card with its state and whose ETA it is](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BOARD) | Every item is a card with its state and whose ETA it is. A release goal shows one line, one bar, an ETA and at most `5` steps. |
| [BOARD-3 A check-in follows the board's order and opens with what slipped](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BOARD) | A check-in follows the board's order and opens with what slipped. A hook blocks a check-in reply in any other layout. |
| [BOARD-4 Text is plain and reads on a phone](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BOARD) | Text is plain and reads on a phone. One email stream carries the check-ins: a page within 5 minutes for anything waiting on me, naming the goal, task, background, question and what to type where; and every hour the whole picture of releases, tasks and goals with progress and ETAs. I answer by reply. |
| [BOARD-5 No state on the board is older than `5 minutes`, and each card says when it was read](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BOARD) | No state on the board is older than `5 minutes`, and each card says when it was read. |
| [BOARD-6 The Viewer, one generated page for each repo, shows three levels: every principle, its ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BOARD) | The Viewer, one generated page for each repo, shows three levels: every principle, its features, and each feature's whole page, every section of it as FEAT-1 lists, with each requirement's built, tested and visible marks and each section's checked count. |

#### Pictures

| Requirement | Complete text |
|---|---|
| [PIC-1 Level 1 shows the whole system: its principles as regions, the features inside each, their b](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PIC) | Level 1 shows the whole system: its principles as regions, the features inside each, their boundaries, and the data that crosses them. |
| [PIC-2 Level 2, one per principle, shows the features that support it, how each one serves it, and ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PIC) | Level 2, one per principle, shows the features that support it, how each one serves it, and their boundaries. |
| [PIC-3 Level 3, one per feature, shows its problem and success metrics, then its flow, with the par](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PIC) | Level 3, one per feature, shows its problem and success metrics, then its flow, with the parts as boxes, the data named on the arrows and no file or code names. Every requirement sits on the part it governs, grouped as an ID, a short label and a count, coloured functional or non-functional, and built or missing, with missing drawn red and dashed. Each setting appears by name with its value. The flow comes first, and the requirements must not drown it. |
| [PIC-4 Every requirement's exact text is findable on its picture, in a strip or a legend, and a che](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PIC) | Every requirement's exact text is findable on its picture, in a strip or a legend, and a check proves that every ID on the feature's page is on the picture, with none missing and none invented. |
| [PIC-5 Text is short, a few words a box](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PIC) | Text is short, a few words a box. Colours go by kind, with a legend, and anything not in the spec is drawn grey as context. |
| [PIC-6 Each component box carries one short, concrete example where one exists, taken from the spec](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PIC) | Each component box carries one short, concrete example where one exists, taken from the spec or the repository's own data and never invented. Where none exists, the box shows none. |
| [PIC-7 Every picture draws a clear wall around what it is about, the system, the principle or the f](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PIC) | Every picture draws a clear wall around what it is about, the system, the principle or the feature. Things outside it may appear only outside the wall, few and small, and only where they cross it: what comes in and what goes out. |

#### Deliver first

[How to use Deliver first](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Deliver-first)

| Requirement | Complete text |
|---|---|
| [DLVR-1 A goal goes from plan to merge without waiting for me](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DLVR) | A goal goes from plan to merge without waiting for me. A red-team break, a plan past its review cap, a budget it has outgrown, a test failing outside the goal's own, or an open design choice doesn't stop it. Each becomes one line on its release's GitHub issue, with the exact words that settle it. |
| [DLVR-2 Only these stop a goal, and nothing else does: a safety class, a change to what a feature ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DLVR) | Only these stop a goal, and nothing else does: a safety class, a change to what a feature promises, a test loosened or deleted, the leak read before any push, and the PR's reached-test run before a merge. |
| [DLVR-3 A release can't be cut while its deliver-first issue has an open line](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DLVR) | A release can't be cut while its deliver-first issue has an open line. At the cut I get the whole list once, grouped by goal, each line with a recommendation, plus one line that accepts them all. A line I don't accept becomes a patch goal before the cut. |
| [DLVR-4 One setting, changed only by my approval, turns deliver-first off for a goal, a task or a ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DLVR) | One setting, changed only by my approval, turns deliver-first off for a goal, a task or a release. Then that scope waits for my word. |

#### Task first

[How to use Task first](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Task-first)

| Requirement | Complete text |
|---|---|
| [FIRST-1 When the operation picks the next goal for a worker or the heavy slot, a goal from one of ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIRST) | When the operation picks the next goal for a worker or the heavy slot, a goal from one of my tasks comes before a fix, patch or tool goal, unless Deliver first's stop list says otherwise. Ties go by the task's priority, then by the goal closest to merging. |
| [FIRST-2 A fix goal may go ahead of a task goal only when that task goal can't reach its merge with](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIRST) | A fix goal may go ahead of a task goal only when that task goal can't reach its merge without it, and there's no workaround the loop already has. The operation names the blocked goal and why no workaround fits. A fix that only makes things cleaner or faster waits. |
| [FIRST-3 When a tool bug hits a task goal, the operation uses a recorded workaround for that goal a](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIRST) | When a tool bug hits a task goal, the operation uses a recorded workaround for that goal at once, opens one issue, and queues the real fix after the current task goals. The workaround never skips anything on Deliver first's stop list. |
| [FIRST-4 When main's own test run is red only on rows that pass on PR runs, task goals keep merging](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIRST) | When main's own test run is red only on rows that pass on PR runs, task goals keep merging on their own green PR runs with no new reds. A red that reaches PR runs or a safety class still stops merges. |
| [FIRST-5 The board shows the schedule in order, each goal marked task or fix, with the reason any f](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIRST) | The board shows the schedule in order, each goal marked task or fix, with the reason any fix is ahead of a task. One line from me reorders it. |

#### Operation

[How to use Monitoring](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Monitoring)

| Requirement | Complete text |
|---|---|
| [OPER-1 There are three layers: one operation session that only governs, one session for each mach](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | There are three layers: one operation session that only governs, one session for each machine, and workers that build one goal each. Each is a Claude Code session. |
| [OPER-2 My words go to the machines word for word, on fixed message forms](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | My words go to the machines word for word, on fixed message forms. A machine's message is never my approval. |
| [OPER-3 In full auto the operation session decides process choices by itself and numbers each one](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | In full auto the operation session decides process choices by itself and numbers each one. Anything that is mine goes to me as a question. |
| [OPER-4 It acts at once on a green pull request left unmerged, a stuck goal, an idle worker or a s](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | It acts at once on a green pull request left unmerged, a stuck goal, an idle worker or a stale status, and every wait has a named cause and an owner. |
| [OPER-5 Routines and publishing stay under my control](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | Routines and publishing stay under my control. Each routine turns off or reschedules with one setting, and writes nothing without its secrets. Publishing to the GitHub wiki never deletes or overwrites a page it didn't write, and can be undone. |
| [OPER-6 No platform limit ever leaves the loop waiting for my typing](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | No platform limit ever leaves the loop waiting for my typing. Each limit, such as a session's message cap, is counted before it's reached, and the loop works inside it by design, never by routing around it through another session. |
| [OPER-7 Nothing waits silently](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | Nothing waits silently. A goal silent for `30 minutes` is acted on, and a tool fault never stops a goal: the step takes the tool's own fallback at once, quotes the refusal word for word and opens one issue. |
| [OPER-8 Every machine session writes one line to its machine log each minute and at every event, a](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-OPER) | Every machine session writes one line to its machine log each minute and at every event, and the operation schedules from that log, not from memory. Each decision cites the line it used, and health fails a machine whose log is older than `5 minutes`. |

### Principle 4 Cheap

#### Budgets

[How to use Guardrails](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Guardrails)

| Requirement | Complete text |
|---|---|
| [BDGT-1 Every step, goal and session has a token budget: `2` times its measured usual, never above](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BDGT) | Every step, goal and session has a token budget: `2` times its measured usual, never above its ceiling in the settings. Spend past a budget is flagged with both figures. |
| [BDGT-2 A task's limit is set in its brief, and a release's budget is the sum of its tasks' limits](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BDGT) | A task's limit is set in its brief, and a release's budget is the sum of its tasks' limits. |
| [BDGT-3 Tokens are read from the agent's own usage report, for every session a step starts and eve](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BDGT) | Tokens are read from the agent's own usage report, for every session a step starts and every governing session. Where no per-session report exists, the figure is an estimate and is marked as one. |
| [BDGT-4 Waiting is done in a script, never by a model, so a wait spends no tokens](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BDGT) | Waiting is done in a script, never by a model, so a wait spends no tokens. |
| [BDGT-5 No goal stops to ask me for more budget](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BDGT) | No goal stops to ask me for more budget. Past its budget a goal is flagged and goes on, and only its task's spending limit stops new work. |
| [BDGT-6 A session past its context line (`500k` for a governor, `600k` for a worker) writes its sn](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BDGT) | A session past its context line (`500k` for a governor, `600k` for a worker) writes its snapshot and is compacted, with nothing lost (MACH-3). |
| [BDGT-7 When the account's weekly use is on pace to run out before its reset, the board says so an](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-BDGT) | When the account's weekly use is on pace to run out before its reset, the board says so and names the three sessions that spent most, with how each figure was measured. |

#### Costs

[How to use Cheap checks](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Cheap-checks)

| Requirement | Complete text |
|---|---|
| [COST-1 Every check records its time, tokens and findings on each run](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-COST) | Every check records its time, tokens and findings on each run. The board shows each check's cost per finding. |
| [COST-2 A check whose last `10` runs, for a kind of change, found nothing but process choices is f](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-COST) | A check whose last `10` runs, for a kind of change, found nothing but process choices is flagged with its total cost. One line from me removes it or keeps it. |
| [COST-3 Each plan records the minutes and tokens of every review it ran](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-COST) | Each plan records the minutes and tokens of every review it ran. The board shows them, and a review past `2` times its usual is flagged. |
| [COST-4 The board shows what each goal, task, release and session has cost so far, against its bud](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-COST) | The board shows what each goal, task, release and session has cost so far, against its budget. |
| [COST-5 Every cost on the board says when it was measured and from how many runs, and a usual draw](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-COST) | Every cost on the board says when it was measured and from how many runs, and a usual drawn from fewer than `20` runs is marked as early. |

#### Cheapest means

[How to use Setup](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Setup)

| Requirement | Complete text |
|---|---|
| [MEANS-1 A light form uses the cheapest means that still covers its risk](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MEANS) | A light form uses the cheapest means that still covers its risk. For example, a mechanical shape check for generated files instead of two readers, or a smaller model for one-pass reviews. Each form says what it gives up. |
| [MEANS-2 Each step runs on the cheapest agent profile that does its job](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-MEANS) | Each step runs on the cheapest agent profile that does its job. One setting maps every step and goal size to a profile, and a step that falls back to another profile says so and records its tokens. |

### Principle 3 Fast

#### Time limits

[How to use Guardrails](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Guardrails)

| Requirement | Complete text |
|---|---|
| [CLOCK-1 Every step on GOAL-2's list has a time limit in settings, with template defaults, and a re](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CLOCK) | Every step on GOAL-2's list has a time limit in settings, with template defaults, and a repo may change them. The checks themselves (health, the docs check, the board) also have limits. |
| [CLOCK-2 Lead time is measured per step and per goal, from my ask to main, and shown on the board](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CLOCK) | Lead time is measured per step and per goal, from my ask to main, and shown on the board. |
| [CLOCK-3 A step over its limit shows as missed with its cause, and the next step starts at once; no](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CLOCK) | A step over its limit shows as missed with its cause, and the next step starts at once; no step waits silently. |
| [CLOCK-4 Each check has a time limit at each level: a goal step, a PR, a merge and a release](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CLOCK) | Each check has a time limit at each level: a goal step, a PR, a merge and a release. A check over its limit shows "missed: <cause>", and the next step starts at once. |
| [CLOCK-5 A step's limit is `2` times the usual time of that step for goals of that size, and never ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-CLOCK) | A step's limit is `2` times the usual time of that step for goals of that size, and never above its ceiling in the settings. |

#### Pull request tests

[How to use Delivery](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Delivery)

| Requirement | Complete text |
|---|---|
| [PRTS-1 A PR runs only the tests its change reaches, chosen by the standard affected-test method, ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRTS) | A PR runs only the tests its change reaches, chosen by the standard affected-test method, and never fewer than that. |
| [PRTS-2 Results for unchanged inputs are reused from the cache, never re-run](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRTS) | Results for unchanged inputs are reused from the cache, never re-run. |
| [PRTS-3 A test cut for time, or not run, fails the checks and names the test and its time](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRTS) | A test cut for time, or not run, fails the checks and names the test and its time. Green means every chosen test ran and passed. |
| [PRTS-4 Tests run as parallel jobs in GitHub Actions, split so each job finishes within `15 minute](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRTS) | Tests run as parallel jobs in GitHub Actions, split so each job finishes within `15 minutes`. |

#### Merge queue

[How to use Delivery](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Delivery)

| Requirement | Complete text |
|---|---|
| [QUEUE-1 A green PR enters the merge queue at once, and the queue tests several PRs together on the](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUEUE) | A green PR enters the merge queue at once, and the queue tests several PRs together on the merged result. |
| [QUEUE-2 A merge never makes another ready PR re-test](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUEUE) | A merge never makes another ready PR re-test. |
| [QUEUE-3 A PR opens within `1 minute`, and any number of goals can open PRs at once](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUEUE) | A PR opens within `1 minute`, and any number of goals can open PRs at once. |
| [QUEUE-4 A green PR reaches main within `10 minutes`](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUEUE) | A green PR reaches main within `10 minutes`. |

#### Quick checks

[How to use Delivery](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Delivery)

| Requirement | Complete text |
|---|---|
| [QUICK-1 Quick checks run before every push through the standard pre-commit framework: lint, the do](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUICK) | Quick checks run before every push through the standard pre-commit framework: lint, the docs check, the private-name scan and the size limits. |
| [QUICK-2 Lint is Ruff for the Python scripts and ShellCheck for the shell scripts, each run as a pr](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUICK) | Lint is Ruff for the Python scripts and ShellCheck for the shell scripts, each run as a pre-commit hook. |
| [QUICK-3 No full test lane runs on the machine](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUICK) | No full test lane runs on the machine. Tests run on GitHub, the full set on main (Pull request tests). A machine runs a lane only when GitHub is unavailable. |
| [QUICK-4 The quick checks finish within `1 minute`](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUICK) | The quick checks finish within `1 minute`. |
| [QUICK-5 A machine runs only the tests GitHub can't run: the rows in the skips list that the change ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-QUICK) | A machine runs only the tests GitHub can't run: the rows in the skips list that the change reaches, before the pull request, and all of them on the main commit before its promotion. Every other test is proven by the full GitHub run on that exact commit, before the promotion to production. |

#### Checks by size

[How to use Checks by size](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Checks-by-size)

| Requirement | Complete text |
|---|---|
| [SIZE-1 The loop sizes each goal at the freeze from its plan](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SIZE) | The loop sizes each goal at the freeze from its plan. Small is at most `3 files and 150 lines` with no gate; medium is at most `10 files`; anything else, and any goal touching a safety class, is large. A label on the goal's GitHub issue shows the size. It only goes up during a goal, and I can change it. |
| [SIZE-2 One settings table lists, for small, medium and large goals, which checks run and in which](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SIZE) | One settings table lists, for small, medium and large goals, which checks run and in which named form, from the plan's reviews to the PR's tests. The template ships defaults, and a change to the table is a pull request I approve. |
| [SIZE-3 Some checks are in every row and can't be lightened: the build gate, the PR's reached-test](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SIZE) | Some checks are in every row and can't be lightened: the build gate, the PR's reached-test run before merge, two leak readers on hand-written text before any push, and every safety class. |
| [SIZE-4 Each lighter form is defined in advance and says what it still covers, such as one review ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SIZE) | Each lighter form is defined in advance and says what it still covers, such as one review round, or one red-team pass with no reruns. A goal never improvises a lighter check. |
| [SIZE-5 Each check names the later check that covers the same risk](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SIZE) | Each check names the later check that covers the same risk. When that later check is certain to run on the same change, the earlier one is skipped, and the record names the cover. One example: the local test run, when the PR's reached-test run on GitHub is the merge evidence. |
| [SIZE-6 Every check a goal skipped or ran light is listed on its release](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-SIZE) | Every check a goal skipped or ran light is listed on its release. The cut shows the list and can require a full run of any of them first. |

### Principle 9 Self-improving

#### Decisions

[Decisions: every choice the spec didn't settle is kept and offered back to it](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID)

| Requirement | Complete text |
|---|---|
| [DCID-1 A decision is a choice a goal or the operation session makes that no Reviewed requirement ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | A decision is a choice a goal or the operation session makes that no Reviewed requirement settles. Each one is recorded when it's made, as a short decision record: the question, the options, the choice and the reason. A choice that goes against a Reviewed requirement isn't a decision: it stops and asks me. |
| [DCID-2 A goal's records are listed on its pull request, and the operation session's on the task o](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | A goal's records are listed on its pull request, and the operation session's on the task or goal they concern. Each record says what it would change in the spec: nothing, a new requirement, or a change to a named requirement or principle, with the proposed text. |
| [DCID-3 A record that would change the spec opens one GitHub issue labelled spec-change, with the ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | A record that would change the spec opens one GitHub issue labelled spec-change, with the proposed text and a link to its pull request. It's a finding (FIND-1), so it sits on its feature's Backlog milestone until I settle it. The same decision seen again adds to that issue. |
| [DCID-4 I'm told about each spec-changing decision once, and no goal waits for my answer](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | I'm told about each spec-changing decision once, and no goal waits for my answer. The check-in lists the new ones since the last, each with what it would change, and the board lists every open one, grouped by feature. |
| [DCID-5 For each feature, the loop gathers its open spec-change issues into one pull request that ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | For each feature, the loop gathers its open spec-change issues into one pull request that edits the page with the proposed text. What I approve lands on the page (FEAT-4), and what I reject closes with my reason. A minor or major release is cut only when none raised by its goals is open. |
| [DCID-6 No question is decided twice](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | No question is decided twice. When a goal meets a question that a settled record already answers, it uses that answer and points at the record. |
| [DCID-7 Recording a decision never stops a goal](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | Recording a decision never stops a goal. No decision record puts a question to me before the merge. |
| [DCID-8 No decision is held only in a session](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-DCID) | No decision is held only in a session. A goal's records are committed on its branch with the step that made them, so a crash or a restart loses none. |

#### Findings

[How to use Health](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Health)

| Requirement | Complete text |
|---|---|
| [FIND-1 Each finding, failing test or unfixed goal finding is one GitHub issue with its evidence, ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIND) | Each finding, failing test or unfixed goal finding is one GitHub issue with its evidence, on its feature's Backlog milestone, until it's settled. |
| [FIND-2 The same finding seen again adds to its issue](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIND) | The same finding seen again adds to its issue. It never opens a second one. |
| [FIND-3 A wrong statement, a missed ETA or a skipped gate is a finding too](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIND) | A wrong statement, a missed ETA or a skipped gate is a finding too. It's corrected where it was made, and the correction says what was said, what was true, the cause and the action. |
| [FIND-4 A finding is settled only by a fix goal that closes its issue, or by my word](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIND) | A finding is settled only by a fix goal that closes its issue, or by my word. An issue closed any other way is reopened. |
| [FIND-5 Everything the loop tells me carries what it was read from and its clock time](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIND) | Everything the loop tells me carries what it was read from and its clock time. |

#### Red team

[How to use Monitoring](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Monitoring)

| Requirement | Complete text |
|---|---|
| [RED-1 Every `60 minutes` a fresh-context reviewer red-teams the live operation, even when nothin](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RED) | Every `60 minutes` a fresh-context reviewer red-teams the live operation, even when nothing on GitHub has changed. It only reads: the board, the pull requests, the issues and the machine logs. |
| [RED-2 Each pass fills one RAID log: the top risk, the assumptions that failed a check, the issue](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RED) | Each pass fills one RAID log: the top risk, the assumptions that failed a check, the issues that block most, and what is waited for and who owns it. |
| [RED-3 Each pass gives a verdict for each principle: its headline measure against its target, wit](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RED) | Each pass gives a verdict for each principle: its headline measure against its target, with the reviewer's reason. |
| [RED-4 Each pass ends with planning suggestions, each naming the goal, task or release it would c](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RED) | Each pass ends with planning suggestions, each naming the goal, task or release it would change. The operation session checks every item against GitHub before acting, and answers each suggestion in the same pass: taken, or why not. |
| [RED-6 Each goal's final plan gets one red-team pass before its build, from a fresh-context reade](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RED) | Each goal's final plan gets one red-team pass before its build, from a fresh-context reader, against every principle. The pass doesn't run again after the plan is fixed: the build's review checks the fixes. |
| [RED-5 A pass doesn't repeat itself](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RED) | A pass doesn't repeat itself. An item that stands unchanged from the last pass is carried by a count, not written again. |
| [RED-7 A goal's red-team break never stops it](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RED) | A goal's red-team break never stops it. A break that makes the plan wrong is fixed in the plan or the build. Every other break becomes a deliver-first line that I settle at the cut. Only the safety list waits. |

### Principle 1 Guided

#### Features

[How to use Documentation](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Documentation)

| Requirement | Complete text |
|---|---|
| [FEAT-1 A feature is one page with one promise, under exactly one principle, written as one source](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | A feature is one page with one promise, under exactly one principle, written as one source file in docs/wiki. Its sections, in this order: Problem, Where it runs, Functional requirements, Non-functional requirements, Non-goals, Success metrics, Tests, Settings, Reference, Revisions. The published GitHub wiki page adds what is generated: today's values, test results, settings and revisions. |
| [FEAT-2 Each requirement is one flat statement, with exactly one success metric and at least one t](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | Each requirement is one flat statement, with exactly one success metric and at least one test. The metric has a target and today's value, and detailed rules go in the tests. A number that could change is a setting: the requirement names it, and the page shows its value from the settings file. |
| [FEAT-3 Every requirement has a permanent ID that's never reused or renumbered](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | Every requirement has a permanent ID that's never reused or renumbered. Tests, issues and pull requests point at that ID. |
| [FEAT-4 Only my approval makes a requirement Reviewed, given as a GitHub review](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | Only my approval makes a requirement Reviewed, given as a GitHub review. I'm the code owner of what I write (the spec pages, the release briefs and the settings file), so a pull request that changes any of it merges only after I approve its latest commit. The loop works as its own GitHub App and can't approve. |
| [FEAT-5 Every feature names the standard, tool or system it follows, with a link and one tag: adop](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | Every feature names the standard, tool or system it follows, with a link and one tag: adopted, adapted or own. Adopted means in use, proven by a file or a GitHub setting. A requirement built on a tool names it in its text, and a home-made tool where an adopted one exists needs a written reason. |
| [FEAT-6 Every Reviewed requirement has at least one passing test on main](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | Every Reviewed requirement has at least one passing test on main. One without shows as "not enforced". |
| [FEAT-7 The docs check runs over the whole spec in under `1 minute`](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | The docs check runs over the whole spec in under `1 minute`. |
| [FEAT-8 A feature stays small enough to review in one sitting: at most `5` functional and `5` non-](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FEAT) | A feature stays small enough to review in one sitting: at most `5` functional and `5` non-functional requirements, and at most `60` words in a requirement. |

#### Goals

[How to use Delivery](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Delivery)

| Requirement | Complete text |
|---|---|
| [GOAL-1 A goal is one change: one GitHub issue and one pull request that closes it](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | A goal is one change: one GitHub issue and one pull request that closes it. It's done when that pull request merges, and a GitHub ruleset lets main change no other way. Its goal file holds its size, what it touches and its done lines (each "Given … when … then …"), which are frozen at the first commit. |
| [GOAL-2 Every goal runs one list of steps: freeze, plan, build, PR, merge, after the merge](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | Every goal runs one list of steps: freeze, plan, build, PR, merge, after the merge. Each step's checks come from one table, by the goal's size. Quick checks run through pre-commit, PR checks in GitHub Actions. The merge goes through GitHub's merge queue on the quick checks and the tests the change reaches; the full test set never blocks it. |
| [GOAL-3 A goal is in exactly one state, held on GitHub](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | A goal is in exactly one state, held on GitHub. Before its pull request opens, its issue's status on the board, a GitHub Project, says queued, running (with its step), waiting (with what it waits for), parked or stopped (with the reason). Then the pull request says it: open, labelled waiting or parked, in the merge queue, merged or closed. |
| [GOAL-4 Every step is logged: start, end, minutes, tokens and result](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | Every step is logged: start, end, minutes, tokens and result. When a step goes wrong (refused, failed, over its time limit or redone), the log says what happened and why, in plain words. The goal's pull request shows the log. |
| [GOAL-5 Each cause gets one suggested fix, to a tool, a setting or a feature, filed once as a GitH](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | Each cause gets one suggested fix, to a tool, a setting or a feature, filed once as a GitHub issue, linked to its step and grouped with the same cause seen again. Every release shows a per-step summary, worst first. A fix is applied only through the normal routes: a bug fix, or your review if it changes a feature. |
| [GOAL-6 A goal's lead time, the time by the clock from freeze to merge, stays within the limit for](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | A goal's lead time, the time by the clock from freeze to merge, stays within the limit for its size. The limit is `2` times the usual lead time of recent goals of that size, and never above the ceiling for that size: `1, 3 and 8 hours` for a small, medium and large goal. |
| [GOAL-7 A goal's token spend stays within the budget for its size](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | A goal's token spend stays within the budget for its size. The budget is `2` times the usual spend of recent goals of that size, and never above the ceiling for that size: `1M, 3M and 6M tokens` for a small, medium and large goal. |
| [GOAL-8 A goal reaches main without a question to me, unless it meets a safety class](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | A goal reaches main without a question to me, unless it meets a safety class. |
| [GOAL-9 Nothing private leaves in a goal's commits, pull request or issues: no private name, path,](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | Nothing private leaves in a goal's commits, pull request or issues: no private name, path, address or key. Before every commit, pre-commit runs the private-name scan and gitleaks. The scan also checks every text posted to GitHub, and GitHub push protection and GitGuardian check every push and pull request for keys. |
| [GOAL-10 A goal survives a crash or a restart](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-GOAL) | A goal survives a crash or a restart. Its work is kept as git commits on its branch, so it resumes at its last finished step and no committed work is lost. |

#### Principles

[How to use Documentation](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Documentation)

| Requirement | Complete text |
|---|---|
| [PRIN-1 There is one fixed list of principles, in a fixed order](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRIN) | There is one fixed list of principles, in a fixed order. Each has a number, a name, a short statement and one headline measure, and it's written, reviewed and revised by the same rules as a requirement. |
| [PRIN-2 Every feature serves exactly one principle, and a principle holds at most `5` features](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRIN) | Every feature serves exactly one principle, and a principle holds at most `5` features. Principle 1 holds the concepts (goal, task, principle, feature, release); every other principle holds the mechanisms for one aspect of them. Each feature says where it runs: in a step of a goal, in a routine, or as a tool of its own. |
| [PRIN-3 Every non-functional requirement names the one aspect it serves: sensed, fast, cheap, smal](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRIN) | Every non-functional requirement names the one aspect it serves: sensed, fast, cheap, small, private, portable, autonomous or self-improving. For one concept and one aspect there is at most one target, written once, on the concept's page, with a number. |
| [PRIN-4 Each headline measure has a target and today's value, taken from real runs and never typed](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRIN) | Each headline measure has a target and today's value, taken from real runs and never typed. Where a requirement already carries that target, the measure points at it. Each principle also shows its adoption: the share of its features' tools that are adopted. |
| [PRIN-5 README and the GitHub wiki's Home show the same picture, generated from the pages: every p](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRIN) | README and the GitHub wiki's Home show the same picture, generated from the pages: every principle with its statement, its headline measure, its adoption and its features, and the grid of targets. Home also shows today's values, refreshed without a pull request. Nobody types any of it. |
| [PRIN-6 Every headline measure is at most `1 day` old, and says when it was measured](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRIN) | Every headline measure is at most `1 day` old, and says when it was measured. |
| [PRIN-7 The list stays short: at most `9` principles, each stated in at most `3` sentences](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-PRIN) | The list stays short: at most `9` principles, each stated in at most `3` sentences. |

#### Releases

[How to use Release](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Release)

| Requirement | Complete text |
|---|---|
| [RLS-1 Three kinds of release, each with one job](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RLS) | Three kinds of release, each with one job. A major is a clean-up (no open issues, an empty known-red list, health green). A minor adds what its brief names. A patch fixes bugs only. Version numbers follow the kind. |
| [RLS-2 Before a major or minor, I approve a release brief: what it's about and what "done" means](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RLS) | Before a major or minor, I approve a release brief: what it's about and what "done" means. The brief is a page in the repo, approved like a requirement. The release is one GitHub milestone, named by its version, that holds its tasks and its due date. A change to the brief is a pull request I approve. |
| [RLS-3 A release contains exactly the task issues in its milestone](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RLS) | A release contains exactly the task issues in its milestone. A task that adds a feature merges to main only once it is in a milestone whose brief I've approved. A fix, a goal whose issue is a problem to fix, merges at any time and ships in the next release, or sooner as a patch cherry-picked onto production. |
| [RLS-4 Main is staging, and the production branch holds only what's released, as in GitLab Flow](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RLS) | Main is staging, and the production branch holds only what's released, as in GitLab Flow. Only a cut changes production: a workflow in GitHub Actions merges main into it, tags the result by Semantic Versioning and publishes a GitHub Release. A goal's merge never cuts a release. Adopting repos run only production, and the template's own loop runs main. |
| [RLS-5 The loop cuts a major or minor by closing its milestone once its tasks are done, and a pat](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RLS) | The loop cuts a major or minor by closing its milestone once its tasks are done, and a patch when fixes have merged. Every cut needs the full test set green on its commit and no known-red entry a branch added. A minor also needs its deliver-first issue settled; a major, its clean-up and my approval in a GitHub environment. |
| [RLS-6 A release is cut within `10 minutes` of becoming whole: its last task done and its gate gr](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RLS) | A release is cut within `10 minutes` of becoming whole: its last task done and its gate green. |
| [RLS-7 A release's ETA is its milestone's due date, and it's a commitment: at least `9 in 10` min](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-RLS) | A release's ETA is its milestone's due date, and it's a commitment: at least `9 in 10` minors are cut by their first due date. A passed one shows as missed, with its cause and a new date. |

#### Tasks

[How to use Delivery](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Delivery)

| Requirement | Complete text |
|---|---|
| [TASK-1 A task is one GitHub issue that holds its brief: its name, what it's for in my words, the ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TASK) | A task is one GitHub issue that holds its brief: its name, what it's for in my words, the requirements it delivers or the issues it fixes, and its spending limit. Its milestone is its release, if it has one. It starts when I open it or add the approved label, and only I edit its brief. |
| [TASK-2 I can add a task at any time by opening a GitHub issue](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TASK) | I can add a task at any time by opening a GitHub issue. It shows on the board, a GitHub Project, with its name, state (queued, running, waiting, done or replaced), the goals it produced and its ETA. A task doesn't need a release to exist. |
| [TASK-3 Tasks are independent of each other](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TASK) | Tasks are independent of each other. A task that needs another one finished names it, and doesn't start before that one is done. Two tasks that touch the same files can both build; the second merges up before its tests. |
| [TASK-4 A task runs as one or more goals, and the loop splits it into goals without asking me](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TASK) | A task runs as one or more goals, and the loop splits it into goals without asking me. Each goal is a sub-issue of the task's issue. The issue is closed as done only when the requirements it delivers meet their targets on main, or the issues it fixes are closed, and all its goals have merged. |
| [TASK-5 Each task has a spending limit, in hours and tokens, set in its brief](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TASK) | Each task has a spending limit, in hours and tokens, set in its brief. At `80%` of the limit, the board warns me. At the limit, the task starts no new goal and asks me one question: continue with a new limit, cut scope, or drop it. |
| [TASK-6 A task's ETA is a commitment: at least `9 in 10` tasks are done by their first ETA, and a ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TASK) | A task's ETA is a commitment: at least `9 in 10` tasks are done by their first ETA, and a passed ETA shows as missed, with its cause and a new one. |
| [TASK-7 At least `9 in 10` tasks finish within their first spending limit](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TASK) | At least `9 in 10` tasks finish within their first spending limit. |

### Principle 2 Sensed

#### Health

[How to use Health](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Health)

| Requirement | Complete text |
|---|---|
| [HLTH-1 Health checks every rule, every principle and every page, and its report gives one verdict](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-HLTH) | Health checks every rule, every principle and every page, and its report gives one verdict per principle. It is deterministic and read-only. |
| [HLTH-2 Each rule is proven able to fire, and what health couldn't read is never shown green](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-HLTH) | Each rule is proven able to fire, and what health couldn't read is never shown green. |
| [HLTH-3 Health computes what the pages show and nobody types: each principle's headline measure an](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-HLTH) | Health computes what the pages show and nobody types: each principle's headline measure and adoption, each requirement's value today, and which Reviewed requirements have no passing test. |
| [HLTH-4 Page layout is checked by markdownlint, and the settings file by its JSON Schema](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-HLTH) | Page layout is checked by markdownlint, and the settings file by its JSON Schema. Health adds only the rules no standard tool covers. |
| [HLTH-5 Health runs every `4 hours` as a scheduled GitHub Actions workflow](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-HLTH) | Health runs every `4 hours` as a scheduled GitHub Actions workflow. Each run says where it ran and what it skipped, and a missed run is caught up at the next start. |
| [HLTH-6 A full health run finishes within `10 minutes`, and the rules that run in the quick checks](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-HLTH) | A full health run finishes within `10 minutes`, and the rules that run in the quick checks fit inside the quick checks' limit. |

#### Reviewer

[How to use Health](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Health)

| Requirement | Complete text |
|---|---|
| [REVW-1 A fresh-context reviewer is a gate, not a report](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-REVW) | A fresh-context reviewer is a gate, not a report. It passes every plan before build and every report that claims done, and nothing it hasn't passed goes on. |
| [REVW-2 The reviewer starts with no context from the session it reviews](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-REVW) | The reviewer starts with no context from the session it reviews. It reads only the goal's issue, its done lines, the change and the pages, and it never edits what it reviews. |
| [REVW-3 Each review ends as pass or fail, recorded on the goal's pull request with its reasons](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-REVW) | Each review ends as pass or fail, recorded on the goal's pull request with its reasons. A fail lists the gaps, and the work returns to the step that owns them. |
| [REVW-4 A plan's reviews run side by side, and the plan is ready when the slowest finishes](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-REVW) | A plan's reviews run side by side, and the plan is ready when the slowest finishes. |

#### Tests

[How to use Regression](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Regression)

| Requirement | Complete text |
|---|---|
| [TEST-1 Every Reviewed requirement, whole flow and fixed issue has its kind of test: requirement, ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | Every Reviewed requirement, whole flow and fixed issue has its kind of test: requirement, flow or defect. A fix leaves a defect test behind. |
| [TEST-2 Tests are pytest tests in one format, each marked with the ID it proves](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | Tests are pytest tests in one format, each marked with the ID it proves. One command runs them everywhere: on a machine, or in GitHub Actions. |
| [TEST-3 A test counts as proven only after it was seen failing](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | A test counts as proven only after it was seen failing. A flaky test is marked, never silently retried, and its first failure stays on record. |
| [TEST-4 No test stays parked](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | No test stays parked. A test known to be red is a strict expected failure in pytest, naming its open GitHub issue and its fix goal. A major release needs none left. |
| [TEST-5 Coverage is measured on main's full run with pytest's coverage plugin, and a drop opens a ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | Coverage is measured on main's full run with pytest's coverage plugin, and a drop opens a finding. |
| [TEST-6 The full test set runs on main every `4 hours` as a scheduled GitHub Actions workflow](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | The full test set runs on main every `4 hours` as a scheduled GitHub Actions workflow. Each run says what it skipped, and a missed run is caught up at the next start. |
| [TEST-7 A full run finishes within `47 minutes`, and each job carries its limit as its timeout in ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | A full run finishes within `47 minutes`, and each job carries its limit as its timeout in GitHub Actions. |
| [TEST-8 The test set stays small: at most `1,300` tests, one for each test file and requirement](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-TEST) | The test set stays small: at most `1,300` tests, one for each test file and requirement. |

#### Fit

| Requirement | Complete text |
|---|---|
| [FIT-1 When I start a task or ask for something, the loop works out every change it needs in the](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | When I start a task or ask for something, the loop works out every change it needs in the principles and in each section of the feature pages, and shows me that with the task's brief as one change. I approve once, for the task, and its goals then start without asking me. |
| [FIT-2 A task's brief has two lists: "In this task", the requirement IDs it delivers and the suc](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | A task's brief has two lists: "In this task", the requirement IDs it delivers and the success metrics it must move, and "Not in this task", which starts from the Non-goals of every feature it touches. Each goal freezes its own two lists from within them, or it can't freeze. |
| [FIT-3 The reviewer asks of every diff: does it do anything the done lines don't ask for, or any](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | The reviewer asks of every diff: does it do anything the done lines don't ask for, or anything the task's "Not in this task" list or a touched feature's Non-goal rules out? A yes fails the review. An idea beyond the done lines becomes a decision record, never code in that goal. |
| [FIT-4 Each requirement states its proof on the real output before the build, and that proof is ](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | Each requirement states its proof on the real output before the build, and that proof is kept as a test that runs again on later changes. Every pull request attaches a sample of that real output beside each requirement it serves. An output-shaped feature keeps one golden sample I approved. |
| [FIT-5 Before merge, a gap reading marks each requirement the goal names as built, tested and vi](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | Before merge, a gap reading marks each requirement the goal names as built, tested and visible in the real output, with evidence, and checks that every section of each page the goal touched still matches what was built. An empty mark or a mismatch blocks the merge unless I accept it as a known gap. |
| [FIT-6 Each feature, task and release shows "delivered as written: N of M", computed, never type](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | Each feature, task and release shows "delivered as written: N of M", computed, never typed, on the feature page's header, in the Viewer and in the check-in. A release is not cut while a gap is unlisted. |
| [FIT-7 Every line of a feature page that promises something, a requirement, a non-goal, a metric](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | Every line of a feature page that promises something, a requirement, a non-goal, a metric or a setting, has a check, or is listed in that page's one open finding. Each page shows "checked: N of M lines" for each section, computed, never typed. |
| [FIT-8 Every success metric shows today's value, measured by a script that Health runs, and neve](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-FIT) | Every success metric shows today's value, measured by a script that Health runs, and never typed. A requirement whose value misses its target, or isn't measured, is a gap: it is listed in its page's open finding and counts against "delivered as written". |

### Principle 5 Small

#### Size limits

[How to use Guardrails](https://github.com/Charlie-org146/agent-workflow-template/wiki/How-to-use-Guardrails)

| Requirement | Complete text |
|---|---|
| [LIMIT-1 One table in the settings holds every size limit: scripts, skills, pages, requirements per](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-LIMIT) | One table in the settings holds every size limit: scripts, skills, pages, requirements per page, words per requirement, tests and files in the package. A script warns at `19,000 bytes` and fails at `20,480 bytes`, which is the Agensi packaging rule, kept as it is. A skill file holds at most `150 lines`. |
| [LIMIT-2 Nothing on main is over its fail line](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-LIMIT) | Nothing on main is over its fail line. The quick checks refuse a push that takes a file over it, through pre-commit's own file-size hook, and health checks main again. |
| [LIMIT-3 Growth is paid for, never hidden](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-LIMIT) | Growth is paid for, never hidden. Reformatting a file only to fit a limit is refused. A file that must grow past its limit is split, or the limit is raised by a pull request I approve. |
| [LIMIT-4 The board shows, for each limit, the file nearest to it and how close it is, so growth sho](https://github.com/Charlie-org146/agent-workflow-template/wiki/spec-LIMIT) | The board shows, for each limit, the file nearest to it and how close it is, so growth shows before it fails. |
