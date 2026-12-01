# Principle 6 inventory: what enforces SAFE, SCAN, GUARD and ACCS, and what turning each off exposes

Read-only inventory (goal retire-p6-inventory). Nothing was changed to make it: no code, setting, row, hook, ruleset or page.

| Label | Value |
|---|---|
| GREP COMMIT (the worktree HEAD every grep ran on; `file:line` below refers to it) | `3292d5047ae7c2c625a6832a97f171ef76d38d3f` |
| BASE (`git rev-parse origin/main`, the local ref, no fetch) | `d1a1cb02957f677ee23f98e0e5287c74b9170941` |
| MERGE-BASE (`git merge-base origin/main HEAD`, used by the done-line-3 diff) | `422189b879464a4f9b50ba631d2923dd046e8f59` |
| Written | Tue Dec 1 2026 |

**Limits, stated once.** Live GitHub settings and rulesets were not queried (no network): each is named with where the repo documents it and marked `live value not queried`; the page never says a setting is on without that qualifier. Git hooks were not read (`.git/hooks` is untracked and can hold private data); they are described from the tracked installer. Completeness means *enumerated by the greps named on this page* at the GREP COMMIT, nothing more. `none found` for dependent goals means none found in this worktree. Private names appear by kind only. Dependents named from the owner's Notes are marked `as stated in the Notes, not verified here`.

## How each entry reads

Seven fields, in this order: **ids** enforced; **kind**; **location** (`file:line`, or a setting name plus the repo document that names it plus `live value not queried`); **what it does**; **if turned off** (what is exposed if this one is off and the others stay on); **still covered by** (the other enforcers of the same ids, or `none`); **dependent goals** (by slug, or `none found`). An enforcer that serves several ids appears once and is cross-referenced from the index. Row tags used in the appendices: `(n)` runs in the nightly lane only, `(c)` covered by a level-one row, `(s)` skips by design, `(k)` known failing; an untagged row runs in the default (land) lane.

## Index: one row per requirement id

The ids come from the four spec pages (grep `^- \*\*<FAMILY>-[0-9]+\*\*` on `docs/wiki/spec-SAFE.md`, `spec-SCAN.md`, `spec-GUARD.md`, `spec-ACCS.md`): **16 ids** (SAFE 3, SCAN 4, GUARD 4, ACCS 5). A loose grep of the same four pages gives the same 16. A shared enforcer counts under every id it serves.

| Id | Statement | Enforcers (entries) | If ALL its enforcers go off |
|---|---|---|---|
| SAFE-1 | The safety classes are one fixed list: deleting what can't be restored, money, security and sandbox settings, private data, and steward merges. | E-code-dlf-safety, E-code-safety_scan, E-code-start_answer, E-code-outcomes | the fixed list of classes stops being applied: goals no longer recognise deletion, money, security settings, private data or steward merges as stops |
| SAFE-2 | A goal that meets a safety class stops and waits for my word, whatever its size. My word is my own approval on GitHub, never a relayed message. | E-code-safety_scan, E-code-start_answer, E-code-ruled, E-code-outcomes, E-record-owner-approvals, E-code-govern_hook | goals meeting a class keep running without the owner's word |
| SAFE-3 | No setting, size or light form removes a safety class. A change to the list is a pull request I approve. | E-code-dlf-safety, E-code-start_answer | a setting, size or light form could drop a class with no pull request the owner approves (the class list is only fixed in code) |
| SCAN-1 | The private-name scan covers everything that leaves the machine, from any session: every commit, push, pull request, issue and comment. | E-code-private-scan, E-hook-private-hooks, E-code-private-release, E-code-private-statuses | a private name, home path or key can be committed, pushed, posted or mailed |
| SCAN-2 | The scan runs as gitleaks rules. The list of private names is a file on the machine that is never committed, and GitHub Actions runs with an empty list. | E-code-private-scan, E-setting-gitleaks | same as SCAN-1; no gitleaks config is tracked here, the scan is the repo's own regex scan |
| SCAN-3 | Private files, the mail address and keys stay on the machine and are never copied. A backup and a release package hold none of them. | E-code-sync-mailenv (partial: a setup checklist line only) | private files, the mail address and keys may be copied into a backup or a package |
| SCAN-4 | A refusal by the scan never repeats the private text it found. It names the file and the line. | E-code-private-refusal | a refusal could repeat the private text it found into a public issue or comment |
| GUARD-1 | A GitHub ruleset refuses direct pushes, force pushes and deletion on main and on production. Merges to main go only through the merge queue, and only the release workflow changes production. No one has a bypass. | E-setting-rulesets, E-code-promote-settings, E-code-private-workerpush | direct or force pushes, deletions and non-queue merges on the protected branches become possible, and nothing checks that the settings still exist |
| GUARD-2 | I'm the code owner of the guards: the workflows, the hooks' settings and the code owners file. A pull request that changes one merges only after I approve it. | E-setting-codeowners | a pull request that changes a workflow, hook setting or the owner file merges without the owner's approval |
| GUARD-3 | A commit that skips the hooks is caught: the same checks run again in GitHub Actions on the pull request, and the skip is flagged. | E-ci-quick-checks, E-hook-private-hooks, E-code-private-statuses | a commit that skipped the local hooks is not caught |
| GUARD-4 | Health reads every guard every `4 hours` and fails when one is off: the rulesets, secret scanning, push protection, the code owners file and the app's access. The OpenSSF Scorecard action scores them. | E-code-health-lean, E-code-promote-settings, E-setting-github-guards | nobody notices a guard being off (the ruleset health check, the hook and private-list read and the setting-level reads are all gone) |
| ACCS-1 | The loop works on GitHub as its own GitHub App, never as me, with only the access it needs: code, pull requests, issues and the project, and nothing in the repo's settings. | E-setting-github-app | automation could act as the owner with broad tokens |
| ACCS-2 | Every GitHub Actions workflow declares its permissions, and none asks for more than its job needs. | E-ci-permissions | a workflow could run with more access than its job needs |
| ACCS-3 | A worker touches only its own goal's branch and state. It can't widen its files or its budget, and it can't resume itself. | E-code-guards, E-code-private-workerpush | a worker could touch other goals' branches, widen its files or budget, or resume itself |
| ACCS-4 | A check-in never edits, commits or pushes. Each routine declares what it may and may not do, and keeps its prompt on the machine. | E-code-govern_hook | a check-in or operation session could edit, commit or push |
| ACCS-5 | Nothing is written outside without my say. A hand tool that writes to GitHub previews by default, and writes only when it's run live. | E-code-preview-default | hand tools could write to GitHub without a preview first |

## SAFE (and what depends on it)

### E-code-dlf-safety

- **ids:** SAFE-1, SAFE-3
- **kind:** code (the class list)
- **location:** `skills/workflow-delivery/scripts/dlf.py:144` (`SAFETY`), `:147` (`WORDS`, one regex per class), `:153` (`PATHS`, security and promise classes by path)
- **what it does:** holds the fixed list of the classes and the words and paths that mark each
- **if turned off:** the classes are no longer defined in one place: every scan below has nothing to match; SAFE-3's rule that no setting removes a class is only as strong as this list
- **still covered by:** E-code-safety_scan reads it; nothing else defines the list
- **dependent goals:** every goal with start items (see appendix D)

### E-code-safety_scan

- **ids:** SAFE-1, SAFE-2
- **kind:** code (scan)
- **location:** `skills/workflow-delivery/scripts/safety_scan.py:43` (`text_classes`), `:54` (`action`), `:112` (`diff_classes`), `:143` (`read_diff`)
- **what it does:** scans a stop's words and a diff and reports every class that matches; its header says no match is never proof of safety for an action, which stays held under operation
- **if turned off:** goals stop being held for deletion, money, security settings, private data, steward merges, promise changes and loosened tests unless a person notices
- **still covered by:** the start review (E-code-start_answer) and the findings closer (E-code-ruled) call it; no independent second scan
- **dependent goals:** every goal's start review and finding close; template-pictures, email-page, email-hourly, row-approval-names-change (the last four as stated in the Notes, not verified here: not in this worktree's goals folder)

### E-code-start_answer

- **ids:** SAFE-1, SAFE-2, SAFE-3
- **kind:** code (start review)
- **location:** `skills/workflow-delivery/scripts/start_answer.py:40` (each item names a class), `:64` (`text_classes` over the goal's words and touches), `:329` (diff read for promise changes)
- **what it does:** the owner's start answer must name a class per item and the goal's words and touched files are scanned; a promise change needs the listed fields
- **if turned off:** a goal could start without its safety items being named and reviewed
- **still covered by:** E-code-safety_scan (same classes) and the ruled closes
- **dependent goals:** every goal that starts (appendix D)

### E-code-ruled

- **ids:** SAFE-2
- **kind:** code (ruled close)
- **location:** `skills/workflow-delivery/scripts/ruled.py:79` (only the tests class may be closed by a ruled close)
- **what it does:** lets a finding of the class `a test loosened or deleted` be closed by a ruling, and nothing else
- **if turned off:** a ruled close could close any class, or the tests class could be closed without the recorded ruling
- **still covered by:** E-code-safety_scan still finds the finding
- **dependent goals:** v110-ruled-test-close-2 (found in .loop/goals); goals that close tests via a ruling (row-approval-names-change, as stated in the Notes, not verified here)

### E-code-outcomes

- **ids:** SAFE-1, SAFE-2
- **kind:** code (outcome classes)
- **location:** `skills/workflow-delivery/scripts/outcomes.py:104` (`diff_classes` and `text_classes` for an outcome)
- **what it does:** computes the classes of what a goal changed, used when an outcome is recorded
- **if turned off:** an outcome would not carry its classes, so a finished goal's safety classes would not be listed
- **still covered by:** E-code-safety_scan at the start; none at the end
- **dependent goals:** every goal that ends with an outcome record

### E-record-owner-approvals

- **ids:** SAFE-2
- **kind:** record path
- **location:** the start-item review and ruled closes in the goal files under `.loop/goals/` (the `APPROVES ... file` token in `.loop/goals/v110-ruled-test-close-2.md`, `v110-gate-hygiene.md`, `v110-board-note.md`, `v110-session-budget-read.md`); the console's C-records and the owner-only safety approvals live outside the repo (outside the repo, in the owner's machine state; not read here)
- **what it does:** the written record that the owner's own word (not a relayed message) approved a class
- **if turned off:** stops would have no record to key off; a worker could not show the owner's word
- **still covered by:** E-code-start_answer, E-code-ruled check the token form
- **dependent goals:** v110-ruled-test-close-2 and the goals in appendix D

## SCAN

### E-code-private-scan

- **ids:** SCAN-1, SCAN-2
- **kind:** code (scan engine)
- **location:** `skills/workflow-delivery/scripts/private.py:56` (`patterns`), `:109` (`commit_places`), `:116` (`places`), `:136` (`scan`); subcommands `where`, `check`, `scan [--base REF]` (`:346` `main`). `check` only reports the pattern list's state and scans nothing
- **what it does:** scans file names, branch names, commit messages and added lines for the case-blind private patterns; the list is a file on the machine, never committed
- **if turned off:** nothing stops a private name, home path, mail address or key from being committed, pushed, posted in a PR or issue, or mailed; the template is public and its goals touch downstream material (as stated in the Notes, not verified here)
- **still covered by:** the three hooks call the same scan; no second scanner (no gitleaks config tracked)
- **dependent goals:** every goal that commits; the starting list's goals (as stated in the Notes, not verified here); see appendix D

### E-hook-private-hooks

- **ids:** SCAN-1, GUARD-3
- **kind:** hook (installed git hooks)
- **location:** installed by tracked code: `skills/workflow-setup/scripts/seed.py:27` (`GUARD = {pre-commit: staged, commit-msg: message, pre-push: push}`), entry `private.py:245` (`hook`; exit 0 pass, 1 a hit, 2 list broken or missing or (in `push` mode) a refused worker push, 64 bad use; 30 s deadline `LOOP_HOOK_DEADLINE`). The installed files are under `.git/hooks`, untracked, not read
- **what it does:** runs the scan on staged text, the commit message and the pushed refs, and (push) refuses a worker pushing outside its branch
- **if turned off:** a private name reaches a commit or push with nothing local to refuse it, and a skipped hook is caught only by CI (E-ci-quick-checks)
- **still covered by:** E-ci-quick-checks reruns the quick checks but NOT the private-name scan (its step at `.github/workflows/quick-checks.yml:36` is named `private-name scan (local only)`)
- **dependent goals:** every goal that commits

### E-code-private-refusal

- **ids:** SCAN-4
- **kind:** code (refusal text)
- **location:** `skills/workflow-delivery/scripts/private.py:130` (`shown_place`), `:162` (`refusal`)
- **what it does:** prints the place (file and line) of a hit with the matched text replaced, never the private text
- **if turned off:** a refusal could echo a private string into a transcript, an issue or a comment
- **still covered by:** none: this is the only formatter
- **dependent goals:** every goal that can be refused by the scan

### E-code-private-release

- **ids:** SCAN-1
- **kind:** code (release and lane gates)
- **location:** `skills/workflow-release/scripts/autorelease.py:55` (the scan before a release push), `skills/workflow-delivery/scripts/routing.py:209` (the private scan as a gate before a Codex step is accepted)
- **what it does:** reruns the scan at release time and before accepting agent output
- **if turned off:** a release push or an accepted agent commit could carry a private name past the hook
- **still covered by:** E-hook-private-hooks (local), E-code-private-scan
- **dependent goals:** every goal that releases or runs under Codex

### E-code-private-statuses

- **ids:** SCAN-1, GUARD-3
- **kind:** code (statuses on a private repo)
- **location:** `skills/workflow-delivery/scripts/private.py:300` (`post_statuses`), `:316` (`pr_result`), `skills/workflow-delivery/scripts/goal_steps.py:186` (no merge until the status posts)
- **what it does:** posts the scan's result as a required status on a pull request of a private repo
- **if turned off:** the merge of a PR in a private repo would no longer wait for the scan
- **still covered by:** E-hook-private-hooks
- **dependent goals:** every goal that opens a PR

### E-setting-gitleaks

- **ids:** SCAN-2
- **kind:** setting
- **location:** SCAN-2 (`docs/wiki/spec-SCAN.md`) says the scan runs as gitleaks rules. No gitleaks configuration is tracked in this tree (`git ls-files` finds none): the scan that exists is E-code-private-scan; live value not queried
- **what it does:** documented requirement; not found as a tracked file
- **if turned off:** not applicable: nothing found to turn off in this tree
- **still covered by:** E-code-private-scan
- **dependent goals:** none found

### E-code-sync-mailenv

- **ids:** SCAN-3 (partial)
- **kind:** code (setup checklist item)
- **location:** `skills/workflow-setup/scripts/sync.py:391` (a setup checklist item `mail-env`: put the mail settings in a mail file outside the repo, run `machine.py apply`, then fill the file it names; keys stay out of the repo)
- **what it does:** tells the person setting up a machine where the mail settings belong; it is a checklist line, not a check that detects mail settings inside the repo
- **if turned off:** a new machine's setup would no longer say to keep the mail settings outside the repo; nothing else on this page detects them in the repo except the private scan when they match a listed pattern. The backup and release-package halves of SCAN-3 were not found as a tracked check
- **still covered by:** E-code-private-scan (only for text that matches a listed pattern)
- **dependent goals:** none found

## GUARD

### E-setting-rulesets

- **ids:** GUARD-1
- **kind:** GitHub setting (rulesets)
- **location:** `docs/wiki/spec-GUARD.md` (GUARD-1) and `docs/wiki/How-to-use-Release.md` name the rulesets on main and production; documented in the repo, live value not queried
- **what it does:** refuses direct pushes, force pushes and deletion on main and production; merges only through the queue; only the release workflow changes production
- **if turned off:** direct and force pushes to main and production become possible, and merges can skip the queue (as stated in the Notes, not verified here)
- **still covered by:** E-code-promote-settings spells out and health-checks the ruleset settings (its check reads GitHub through `gh`, not run here); the private hook also refuses a worker's push outside its branch (E-code-private-workerpush)
- **dependent goals:** goals that merge: every goal that reaches pr; promotion goals (promote.yml, E-ci-permissions)

### E-code-promote-settings

- **ids:** GUARD-1, GUARD-4, ACCS-1
- **kind:** code (ruleset settings and health check)
- **location:** `skills/workflow-release/scripts/promote_settings.py:25` (`SETTINGS`: main requires the quick-checks status check, the merge queue on main, production blocks every push, force push and deletion with the GitHub Actions app as its one bypass actor, the `production` environment, the `promote-*` tag ruleset, the pinned full-run workflow), `:43` (`rulesets`, which reads the rulesets through `gh`), `:82` (the per-setting health check); used by `skills/workflow-release/scripts/promote.py:95` and `promote.py`'s gate; `settings`, `health` and `pin` subcommands
- **what it does:** spells out the exact settings the owner applies on GitHub and, when run, names every one that is missing; also lists any workflow that pushes production besides promote.yml
- **if turned off:** nothing in the tree would name a missing or loosened ruleset, branch protection or the production bypass actor, and the promotion gate would lose its pin; the settings themselves live on GitHub (live value not queried)
- **still covered by:** E-setting-rulesets (the live settings), E-ci-quick-checks (the required check)
- **dependent goals:** promotion goals (promote.yml); v110-production-gate (found in .loop/goals)

### E-setting-codeowners

- **ids:** GUARD-2
- **kind:** GitHub setting (code owner)
- **location:** GUARD-2 (`docs/wiki/spec-GUARD.md`) requires a code owners file: no `CODEOWNERS` file is tracked in this tree; live value not queried
- **what it does:** documented requirement; not found as a tracked file
- **if turned off:** not applicable in the tree; a pull request that changes a workflow or a hook setting would merge without the owner's review if the live setting is also absent (not queried)
- **still covered by:** none found
- **dependent goals:** none found

### E-ci-quick-checks

- **ids:** GUARD-3
- **kind:** CI step
- **location:** `.github/workflows/quick-checks.yml:3` (header: the same checks run again on every PR and push to main), `:55` (opens one issue for a failing push, GUARD-3)
- **what it does:** reruns the quick checks in GitHub Actions and flags a push that skipped the hooks; the private-name scan is local only (header of the same file)
- **if turned off:** a commit that skipped the local hooks would not be caught
- **still covered by:** the local hooks (E-hook-private-hooks)
- **dependent goals:** every goal that pushes; v110-main-checks-green and v110-main-red (found in .loop/goals)

### E-code-health-lean

- **ids:** GUARD-4
- **kind:** code (health read)
- **location:** `skills/workflow-health/scripts/lean.py:317` (hooks not installed), `:318` (the private-name list is broken), `skills/workflow-health/scripts/workflows.py:328` (reads the repo visibility through `private.py visibility`)
- **what it does:** health reads the hooks and the private list and fails when one is off or broken; the ruleset and branch-protection read is in E-code-promote-settings; no secret scanning, push-protection, code-owner or Scorecard read was found in code
- **if turned off:** a hook removed or a private list broken would not show in health
- **still covered by:** E-hook-private-hooks fail closed (exit 2 on a broken list)
- **dependent goals:** none found

### E-setting-github-guards

- **ids:** GUARD-4
- **kind:** GitHub setting (secret scanning, push protection, code owners, app access, Scorecard)
- **location:** named in `docs/wiki/spec-GUARD.md` (GUARD-4); the OpenSSF Scorecard action is not found in `.github/workflows`; live value not queried
- **what it does:** documented requirement: GitHub features the owner turns on
- **if turned off:** not applicable in the tree
- **still covered by:** E-code-health-lean (hooks and list only)
- **dependent goals:** none found

## ACCS

### E-setting-github-app

- **ids:** ACCS-1
- **kind:** GitHub setting (the loop's own GitHub App)
- **location:** `docs/wiki/spec-ACCS.md` (ACCS-1); no code in `skills` or `.github` names a GitHub App; live value not queried
- **what it does:** documented requirement: the loop acts as its own app with only the access it needs
- **if turned off:** not applicable in the tree: automation could act with the owner's identity and broad tokens if the live setting is absent (not queried)
- **still covered by:** E-ci-permissions limits each workflow's token
- **dependent goals:** none found

### E-ci-permissions

- **ids:** ACCS-2
- **kind:** CI step (permissions blocks)
- **location:** `.github/workflows/promote.yml:22`, `quick-checks.yml:11`, `regression-flaky.yml:7`, `regression-pr.yml:7`, `regression.yml:20` (and a job block at `:810`), `release.yml:14`; `row-times.tsv` in that folder is a data file, not a step
- **what it does:** each workflow declares its permissions (read the blocks at the lines named: promote.yml and release.yml take contents write, the others contents read, with issues write in quick-checks.yml, regression.yml and regression-flaky.yml, which sets `permissions: {}` at the top and grants per job)
- **if turned off:** a workflow without a block would take the repository default token, which may be broader than the job needs (live default not queried)
- **still covered by:** each block is its own limit; nothing else checks them
- **dependent goals:** every goal that edits a workflow; promotion goals

### E-code-guards

- **ids:** ACCS-3
- **kind:** code (guards and goal rules)
- **location:** `skills/workflow-delivery/scripts/guards.py` (header: format rules bind later steps, the operation repairs resume, touches and findings; imports `private` and `lanekit`; `guards.py known` prints the rule ids); `skills/workflow-delivery/scripts/role.py:19` (`guard`: goal steps run only when `LOOP_ROLE` is `worker`, otherwise they refuse), called by `goal.py`
- **what it does:** keeps a worker to its own goal's state: touches and findings are repaired by the operation, not by the worker
- **if turned off:** a worker could widen its files, resume itself or edit its findings
- **still covered by:** E-code-private-workerpush (branch scope on push), the lane's allow-list check
- **dependent goals:** every running goal; guard-fixes, loop-guards, guards-null-report, worker-push-guard (found in .loop/goals)

### E-code-private-workerpush

- **ids:** ACCS-3, GUARD-1
- **kind:** code (worker push scope)
- **location:** `skills/workflow-delivery/scripts/private.py:194` (`worker_push`), called from `hook push` (`:245`)
- **what it does:** refuses a worker's push that is not to its own goal's branch (and refuses when it cannot read where the push runs)
- **if turned off:** a worker could push to another goal's branch or to main from a goal worktree
- **still covered by:** E-setting-rulesets (live value not queried)
- **dependent goals:** worker-push-guard (found in .loop/goals); every worker goal

### E-code-govern_hook

- **ids:** ACCS-4, SAFE-2
- **kind:** hook (Claude PreToolUse)
- **location:** `skills/workflow-monitoring/scripts/govern_hook.py` (header: the operation session never edits code, commits or pushes; `check` mode prints BLOCK or PASS); wired by `skills/workflow-setup/scripts/agents.py:195` (`HOOKS`)
- **what it does:** blocks Edit, Write and the git commit, push, merge, rebase, reset, cherry-pick, revert, am and pull commands in the operation session
- **if turned off:** an operation session or a check-in could edit, commit or push on its own
- **still covered by:** the merge and release steps are allowed through it by design; nothing else blocks the operation session
- **dependent goals:** every goal run under an operation session (appendix D)

### E-code-preview-default

- **ids:** ACCS-5
- **kind:** code (hand tools preview)
- **location:** `skills/workflow-monitoring/scripts/schedule.py:125` (prints `nothing recorded (preview); add --live to record and file`); other hand tools were not checked one by one
- **what it does:** a hand tool that writes to GitHub previews unless run live
- **if turned off:** a hand tool could write to GitHub without a preview
- **still covered by:** none found
- **dependent goals:** none found (not every hand tool was read; the grep named here found this one)

### E-code-reply_hook

- **ids:** none (not an enforcer of any of the 16 ids)
- **kind:** hook (Claude Stop)
- **location:** `skills/workflow-monitoring/scripts/reply_hook.py` (header: the operation session's reply format, kept by a Stop hook, MON-5); wired by `skills/workflow-setup/scripts/agents.py:195` (`HOOKS`)
- **what it does:** checks that an operation session's reply to a check-in has the required layout; listed in the owner's starting list, but no SAFE, SCAN, GUARD or ACCS id is enforced by it
- **if turned off:** the reply layout is no longer enforced; no P6 exposure found in the code
- **still covered by:** none (not a P6 enforcer)
- **dependent goals:** none found

## Appendix A: the reverse sweeps

Two sweeps ran over the whole tracked tree at the GREP COMMIT. Recount commands: sweep 1 `git grep -lE 'private\.py|safety_scan|guards\.py|govern_hook|reply_hook'`; sweep 2 `git grep -lE '(SAFE|SCAN|GUARD|ACCS)-[0-9]+|APPROVES|safety class'`. Sweep 1 found 221 files and sweep 2 found 111. Every hit is an enforcer (named entry), `caller, not an enforcer`, or grouped below by directory.

### A1: hit files outside goals, toys, designs and the wiki (file:line of the first match)

| File | First match | Role |
|---|---|---|
| `.github/workflows/quick-checks.yml` | 3: # and again on every push to main (GUARD-3: a push that skipped the local hooks is caught  | enforcer: E-ci-quick-checks |
| `.loop/START.md` | line 50 | caller or mention, not an enforcer |
| `.loop/config.json` | line - | caller or mention, not an enforcer |
| `.loop/findings.md` | line 15 | caller or mention, not an enforcer |
| `.loop/readme-gap-table.md` | line 13 | caller or mention, not an enforcer |
| `.loop/regression.tsv` | line 69 | caller or mention, not an enforcer |
| `.loop/sources/frozen-source-v1.1.0-rev4.md` | line 12 | caller or mention, not an enforcer |
| `CHANGELOG.md` | line 918 | caller or mention, not an enforcer |
| `DECISIONS.md` | line 336 | caller or mention, not an enforcer |
| `README.md` | line 137 | caller or mention, not an enforcer |
| `dev/machine_ops.py` | line 47 | caller or mention, not an enforcer |
| `docs/designs/skill-size-2-plan.md` | line 82 | caller or mention, not an enforcer |
| `docs/release-brief-1.1.0.md` | line 10 | caller or mention, not an enforcer |
| `docs/triage-2026-11-14.md` | line 234 | caller or mention, not an enforcer |
| `skills/loop-files.md` | 322: / 'PRIVATE_LIST' / the private-name list can't be read, holds an invalid pattern, or the s | caller or mention, not an enforcer |
| `skills/workflow-delivery/SKILL.md` | 142: the finding's own row, 'finding:SLUG:N', seen red, and a fresh reader's reply ending 'VERD | caller or mention, not an enforcer |
| `skills/workflow-delivery/references/commands.md` | 64: the rule ids known when it started ('guards.py known' prints them), and a refusal names th | caller or mention, not an enforcer |
| `skills/workflow-delivery/scripts/fit.py` | 104: frozen small (exactly true) with no safety class or risky path; any odd value in the goal  | caller or mention, not an enforcer |
| `skills/workflow-delivery/scripts/goal_steps.py` | 186: print("NEXT: no merge until the status posts: private.py statuses --head %s --ok" % head) | enforcer: E-code-private-statuses |
| `skills/workflow-delivery/scripts/guards.py` | 3: repairs (resume, touches, findings). Imported by goal.py; 'guards.py known' prints the rul | enforcer: E-code-guards |
| `skills/workflow-delivery/scripts/outcomes.py` | 2: """DLF-1.3 after the start. A marked goal's stop never waits on the owner: it is a recorde | enforcer: E-code-outcomes |
| `skills/workflow-delivery/scripts/private.py` | 5: usage: private.py where / check / scan [--base REF] | enforcer: E-code-private-scan / -hooks / -refusal |
| `skills/workflow-delivery/scripts/proctree.py` | 375: gov = importlib.util.spec_from_file_location("govern_hook", os.path.join(os.path.dirname(o | caller or mention, not an enforcer |
| `skills/workflow-delivery/scripts/routing.py` | 209: "private scan" if gate(os.path.join(here, "private.py"), "scan", "--base", base) else | enforcer: E-code-private-release |
| `skills/workflow-delivery/scripts/ruled.py` | 4: LOOP_CONSOLE_RECORDS) whose answer field is ONLY 'APPROVES <slug> <file>' tokens, separate | enforcer: E-code-ruled |
| `skills/workflow-delivery/scripts/safety_scan.py` | 2: """DLF-1.3's safety classes (E7, CEO B1, E10): one scan for a stop's words and one for a d | enforcer: E-code-safety_scan |
| `skills/workflow-delivery/scripts/sizing.py` | 118: return "large", "%s; safety class %s" % (nums, ", ".join(safety)) | caller or mention, not an enforcer |
| `skills/workflow-delivery/scripts/sizing_rules.py` | 36: "safety-classes": {"full": _f(1, "safety classes ask the owner")}, | caller or mention, not an enforcer |
| `skills/workflow-delivery/scripts/start_answer.py` | 13: import safety_scan  # noqa: E402 | enforcer: E-code-start_answer |
| `skills/workflow-delivery/scripts/task_start.py` | 26: """The one answer form for a later safety class, matched to its key; anything else changes | caller or mention, not an enforcer |
| `skills/workflow-docs/scripts/criteria.py` | 312: # True: delegated (operation-top:delegated:TDn:DOC-2:rN), DOC-2 has rN, no safety class; F | caller or mention, not an enforcer |
| `skills/workflow-docs/scripts/criteria_spec.py` | 46: refuse("[REV-RECORD] a delegated record can't revise this: its text or the asking words ar | caller or mention, not an enforcer |
| `skills/workflow-docs/scripts/deployments.py` | 239: """The safety class (auto.CLASSES, read from workflow-monitoring, never copied) the text f | caller or mention, not an enforcer |
| `skills/workflow-docs/scripts/milestones.py` | 292: no("REV-RECORD", "a delegated record can't revise this: its text or the asking words are i | caller or mention, not an enforcer |
| `skills/workflow-docs/scripts/spec_data.tsv` | 149: id SCAN-1 spec-SCAN.md | caller or mention, not an enforcer |
| `skills/workflow-health/references/commands.md` | 61: / / 'auto-safety' / an AUTO line in loop/auto.log whose question or answer is in a safety  | caller or mention, not an enforcer |
| `skills/workflow-health/scripts/lean.py` | 318: found += ["the private-name list is broken (python3 private.py check names the line)"] * ( | enforcer: E-code-health-lean |
| `skills/workflow-health/scripts/workflows.py` | 328: seen = child(script("workflow-delivery", "private.py") + ["visibility"], tree, env, 30, lo | enforcer: E-code-health-lean |
| `skills/workflow-monitoring/SKILL.md` | 89: build.** 'operate.py run' loops 'watch --once', 'board.py board', 'board_page.py', 'replan | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/auto.py` | 2: """Full auto (MON-11, o118): the operation session answers every waiting decision that nam | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/board_model.py` | 383: spec = importlib.util.spec_from_file_location("one_review_scan", os.path.join(os.path.dirn | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/checkin.py` | 21: import govern_hook | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/govern_hook.py` | 5: usage: govern_hook.py          the PreToolUse hook: reads the hook's JSON on stdin, prints | enforcer: E-code-govern_hook |
| `skills/workflow-monitoring/scripts/layers.py` | 159: """Record that this operation session runs as a machine, for reply_hook.py's machine mode. | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/machines.py` | 110: return None, "safety class or review reads: merge.py SLUG alone" | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/mailbox.py` | 185: return 2, "REFUSED: safety class %s needs the owner's words (--owner-words oN listing %s o | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/notify.py` | 315: ("hooks", os.path.exists(os.path.join(root, hook)) and "reply_hook" in (open(mine).read()  | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/proctree.py` | 375: gov = importlib.util.spec_from_file_location("govern_hook", os.path.join(os.path.dirname(o | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/replan.py` | 314: spec = importlib.util.spec_from_file_location("pf_private", os.path.join(os.path.dirname(o | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/reply_hook.py` | 4: usage: reply_hook.py              the Stop hook: reads the hook's JSON on stdin | enforcer: E-code-reply_hook (not a P6 enforcer) |
| `skills/workflow-monitoring/scripts/schedule.py` | 101: """The operation's own checks (auto.py): a safety class in the words, a risky path, or an  | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/schedule_load.py` | 264: notes.append("first: key of %s names %s, which it does not block (or it is no queued task  | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/sessions.py` | 84: import govern_hook | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/sizeline.py` | 3: (up only, with the owner's words, never under a safety class; sizing.override does the wor | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/unattended.py` | 283: counts = [text.count(name) for name in ("reply_hook.py", "govern_hook.py")] | caller or mention, not an enforcer |
| `skills/workflow-monitoring/scripts/watch.py` | 240: tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-deli | caller or mention, not an enforcer |
| `skills/workflow-regression/scripts/lanes_cli.py` | 290: probe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflow-del | caller or mention, not an enforcer |
| `skills/workflow-regression/scripts/proctree.py` | 375: gov = importlib.util.spec_from_file_location("govern_hook", os.path.join(os.path.dirname(o | caller or mention, not an enforcer |
| `skills/workflow-release/scripts/autorelease.py` | 55: return "the private scan failed (%s); nothing was pushed" % error, "run private.py check,  | enforcer: E-code-private-release |
| `skills/workflow-setup/SKILL.md` | 129: - '/workflow-setup govern-hook' — Adds the operation session's govern-only PreToolUse hook | caller or mention, not an enforcer |
| `skills/workflow-setup/scripts/agents.py` | 195: HOOKS = {"reply_hook.py": ("Stop", None, "it checks only the operation session's reply lay | enforcer: E-code-govern_hook (hook wiring) |
| `skills/workflow-setup/scripts/seed.py` | 33: [ -f "$S" ] // fix "private.py is gone (the skills moved?)" | enforcer: E-hook-private-hooks (installer) |
| `skills/workflow-setup/scripts/settings.py` | 81: ("reply_hook", REPO, True, "false turns off the reply-format hook (setup.py --reply-hook i | caller or mention, not an enforcer |
| `skills/workflow-setup/scripts/setup.py` | 94: refuse, HOOKS, reply_hook = agents.refuse, agents.HOOKS, agents.reply_hook | caller or mention, not an enforcer |
| `skills/workflow-setup/scripts/survey.py` | 211: HELD = ("auto_approve", "auto_merge", "full_auto", "mend", "resume_on_limit", "pr_bumps_ve | caller or mention, not an enforcer |

### A2: grouped by directory

| Directory | Files from sweep 1 | Files from sweep 2 |
|---|---|---|
| `(root)` | 2 | 2 |
| `.github/workflows` | 0 | 1 |
| `.loop` | 5 | 4 |
| `.loop/designs` | 7 | 2 |
| `.loop/goals` | 116 | 31 |
| `.loop/sources` | 0 | 1 |
| `.loop/tasks` | 0 | 3 |
| `dev` | 1 | 0 |
| `dev/toy` | 51 | 13 |
| `dev/toy/fixtures` | 0 | 2 |
| `docs` | 1 | 1 |
| `docs/designs` | 1 | 0 |
| `docs/wiki` | 3 | 26 |

The `.loop/goals` hits are goal files that mention a script or an id; they are listed as goals in appendix D, not as enforcers. The `dev/toy` hits are toy scripts; rows that run them are in appendix B. The `docs/wiki` hits are the spec and feature pages that state the requirements (spec pages: ids; the other pages cite them).

## Appendix B: regression rows that run the scripts (through the toy scripts)

No row has a SAFE, SCAN, GUARD or ACCS id in column 4 (goal): that match returns nothing for a case-sensitive, start-anchored match. Rows reach the scripts through commands. Direct: 1 row whose command names a script (`reply-hook-scope`, which runs the reply-hook toy). Through toys: the 48 toy scripts below name a script; the rows are the rows whose command names that toy. A row that calls a dispatcher script (test-rows.sh, test-defect.sh) is listed under the dispatcher, resolved one level only (the page does not read each dispatcher case). Whether a toy asserts P6 behaviour is not judged per row here. Recount: `git grep -l -E 'private\.py|safety_scan|guards\.py|govern_hook|reply_hook' -- dev/toy`, then `awk -F'\t' '$3 ~ /<toy name>/ {print $1}' .loop/regression.tsv`. Tags as defined above; distinct rows: 184; row references: 188.

| Toy script | Rows (lane tags) |
|---|---|
| `dev/toy/test-adoption-proof.py` | adopt-stamps-version, adopt-prerequisites, private-names-scoped |
| `dev/toy/test-agent-routing.py` | agent-routing, routing-timeout-tree |
| `dev/toy/test-blockers-first.py` | blockers-first |
| `dev/toy/test-checkin-view.py` | mon5-checkin-machine-line, mon16-checkin-grouped, defect-4496-checkin-goal-lines, ops-findings-filed |
| `dev/toy/test-console.py` | console-package-1, console-package-2, console-package-3, console-package-4, console-package-5, console-package-6, console-package-7 |
| `dev/toy/test-defects-a.py` | pr-body-no-home-3841, pr-statuses-only-lane-3840, tests-links-workflow-3839, app-refuses-headless-4184 |
| `dev/toy/test-delivery-prd.sh` | del6-depth-by-size, del7-kill-resume, del9-pr-refuses, issue-38-verdicts, issue-117-github-touches, grd4-budget |
| `dev/toy/test-delivery-release.sh` | del5-patch-default, del9-merge-refuses, issue-129-docs-published |
| `dev/toy/test-deployments.sh` | deploy-section-optional, pull-ff-only-passes, deployments-counts-pages, readme-commands-in-command-map |
| `dev/toy/test-dlf-merge.py` | dlf-merge-on-green |
| `dev/toy/test-dlf-scan.py` | dlf-scan-every-path |
| `dev/toy/test-dlf-wire.py` | dlf-lines-not-waits, dlf-setting-off-waits |
| `dev/toy/test-full-auto-files.py` | full-auto-no-new-file |
| `dev/toy/test-goal.sh` | frozen-done-lines(n), stop-after-3-tries(n), auto-approved(n), pending-none-goes-on, pending-real-waits, goal-commands-page(n), goal-pr-regenerates-start(n), goal-pr-push-retried(n), goal-pr-push-error(n) |
| `dev/toy/test-govern-notes.py` | mon16-notes-pass |
| `dev/toy/test-guard-enforce.sh` | set8-hooks, grd10-install-hooks |
| `dev/toy/test-guards-null-report.sh` | guards-null-report-reset, guards-null-report-writers, guards-null-report-nofiles, guards-null-report-bind-mend |
| `dev/toy/test-guards.sh` | guards-rule-start, guards-resume(k), guards-worker-role, guards-extra, grd4-touches |
| `dev/toy/test-hard-eta.py` | eta-freeze, eta-health-missing, eta-budget-raise, eta-checkin-table, eta-health-rules |
| `dev/toy/test-history-rows.py` | history-rows-fail-closed |
| `dev/toy/test-hook-count.py` | hook-count |
| `dev/toy/test-hooks-once.py` | set13-hooks-once, set13-hooks-once-bullet |
| `dev/toy/test-lane-memory.py` | lane-memory-not-counted |
| `dev/toy/test-lanes.sh` | lanes-reuse, lanes-pr-affected, reg7-unmapped-tier |
| `dev/toy/test-local-schedule.sh` | ls-plist(s), ls-private-tick(s), ls-private-no-workflow(s), ls-narrow-triggers(s), ls-log-bounded(s), ls-judge-login(s)(k), ls-usage-steps(s), ls-nothing-in-repo(s), ls-size-budget(s)(k), aut-email-secrets(s), grd7-round-cost(n)(s) |
| `dev/toy/test-machine-status.py` | machine-status-line, mon16-machine-line, mon17-this-pod-only |
| `dev/toy/test-machine.sh` | machine-apply-installs, machine-no-private, machine-task-layout, machine-no-prompt-mode, machine-done-3, machine-done-4, machine-done-5, machine-done-6, machine-done-7, machine-done-8, machine-done-9, machine-done-10, machine-done-11, machine-done-12, machine-hook-state, machine-health-rule, machine-guide-monitoring |
| `dev/toy/test-merge-guard.sh` | merge-guard-base-head(k), merge-reach-fail-closed, grd6-head-moved |
| `dev/toy/test-merge-refused.py` | merge-refused-failed |
| `dev/toy/test-merge-unblock.py` | stale-comments-only-3122, grd2-pr-lane-holds-merge-slot, del5-merge-forwards-checkout, grd4-worker-commit-main-refused, defect-5386-restamp-no-identity |
| `dev/toy/test-migration.sh` | migration-clean, migration-base-config, migration-robustness(k), migration-fix-sched-task |
| `dev/toy/test-monitoring-prd.sh` | mon4-checkin-no-board, mon6-merged-frees, mon7-govern-blocks, mon11-full-auto, mon12-pool, deps-graph-94, slot-pool-112, merged-frees-175, grd8-silent-worker |
| `dev/toy/test-package-hang.sh` | package-hang-stdin, package-hang-bound, package-hang-slot, package-hang-no-skills-file |
| `dev/toy/test-pods.sh` | pods-docs, pods-owner, pods-lock, pods-independent, pods-blocks, pods-size, mon13-two-layers, mon14-repo-blocks, mon15-pod-owner, make-room-3-package, make-room-b-3-package |
| `dev/toy/test-pr-tries.sh` | ptb-mend |
| `dev/toy/test-private-checks.py` | private-checks-classify, private-checks-run-local, private-checks-stop |
| `dev/toy/test-push-guard.sh` | worker-push-guard-refuse, worker-push-guard-allow, worker-push-guard-unaffected |
| `dev/toy/test-quiet-import.py` | quiet-plain-import-4892 |
| `dev/toy/test-reply-deps.py` | mon14-reply-deps-whole |
| `dev/toy/test-reply-hook.sh` | reply-hook-blocks(k), reply-hook-scope, reply-hook-checkin-123(k) |
| `dev/toy/test-reply-repo-blocks.py` | mon14-reply-repo-blocks |
| `dev/toy/test-scan-closed.py` | scan-fail-closed |
| `dev/toy/test-scan-sites.sh` | del9-scan-sites(k) |
| `dev/toy/test-setup-adopt.sh` | set1-health-bracket, set1-docs-format, set2-layers-show, set8-local-setting-refused, setup-zero-tests-119, setup-refusal-writes-120, defect-5727-smoke-private-list |
| `dev/toy/test-statuses.sh` | st-pass, st-public-zero, st-union-contexts(k), st-setup-readonly |
| `dev/toy/test-tasks.py` | tasks-list-states, tasks-needs-wait, tasks-on-surfaces, tasks-briefs-real, tasks-bad-briefs, tasks-rows-only-added, board-views-rows-add-only |
| `dev/toy/test-three-level.py` | worker-refuses, stuck-stays-top, status-graph-board, reply-hook-scope, mon11-full-auto, unattended-sends-warn, mon16-machine-line, lane-memory-not-counted |
| `dev/toy/test-token-diet.py` | token-diet-step-tokens, token-diet-op-rows, token-diet-budget, token-diet-quiet, token-diet-layout, token-diet-output-cap |

Toy files that name a script but that no row's command names (so no row runs them directly): `dev/toy/hist.py`, `dev/toy/test-one-review-decide.py` and the data file `dev/toy/adoption-golden.tsv`. The direct row (a row command that names a script itself) is `reply-hook-scope`.

## Appendix C: rows through the old requirement ids

Rows whose goal (column 4) is an old page requirement that `skills/workflow-docs/scripts/spec_data.tsv` maps to one or more P6 ids (33 old ids map; 81 rows carry one). An old id maps to several new ids, so this is a coarse link, NOT per-id coverage (ids that share the same old requirements show the same list): the row guards the old requirement, which spreads over the ids listed. Recount: read the `old` lines of that file whose mapped ids include a P6 id, then `awk -F'\t' '$4 ~ /^<old id>/' .loop/regression.tsv`.

| P6 id | Rows through an old id (lane tags) |
|---|---|
| ACCS-1 | mon7-govern-blocks, pull-ff-only-passes, machine-no-prompt-mode, grd4-touches, grd4-budget, grd4-govern, mon16-notes-pass, perms-undeclared, perms-repo-ok, perms-settings-tracked, perms-no-repo-deny, grd4-worker-commit-main-refused, desk-lists, desk-lists-4805 |
| ACCS-2 | mon7-govern-blocks, pull-ff-only-passes, machine-no-prompt-mode, grd4-touches, grd4-budget, grd4-govern, mon16-notes-pass, perms-undeclared, perms-repo-ok, perms-settings-tracked, perms-no-repo-deny, grd4-worker-commit-main-refused, desk-lists, desk-lists-4805 |
| ACCS-3 | mon7-govern-blocks, pull-ff-only-passes, machine-no-prompt-mode, grd4-touches, grd4-budget, grd4-govern, mon16-notes-pass, perms-undeclared, perms-repo-ok, perms-settings-tracked, perms-no-repo-deny, grd4-worker-commit-main-refused, desk-lists, desk-lists-4805 |
| ACCS-4 | mon7-govern-blocks, pull-ff-only-passes, machine-no-prompt-mode, grd4-touches, grd4-budget, grd4-govern, mon16-notes-pass, perms-undeclared, perms-repo-ok, perms-settings-tracked, perms-no-repo-deny, grd4-worker-commit-main-refused, desk-lists, desk-lists-4805 |
| ACCS-5 | grd5-regression-dry(n), grd5-health-close, issues-live-only-ci, issues-rest-fallback, issues-main-only |
| GUARD-1 | grd6-head-moved |
| GUARD-3 | grd6-head-moved |
| SAFE-1 | dlf-lines-not-waits, dlf-budget-raises, dlf-only-safety-waits, dlf-scan-every-path, dlf-cut-refuses-open, dlf-setting-off-waits, dlf-merge-on-green, orv-start-review, orv-no-owner-wait, orv-safe-option, orv-checkin-revert, orv-checks-stay, task-start-record, ruled-test-close |
| SAFE-2 | dependency-held(n), no-line-in-governor, failed-waits-mender(n), worker-refuses, one-way-to-run, operate-all(n), session-assign, session-board-issue98, report-done-final, guards-resume(k), guards-worker-role, mon6-merged-frees, merged-frees-175, worker-save-159, issue-117-bind-self, mon13-two-layers, guards-null-report-bind-mend, stop-tree-session-tool, mon8-silent-worker, operation-checkout-ff, who-merges-report(k), operate-toy-no-check, unattended-sends-warn, blockers-first, runs-skips-non-dict, app-refuses-headless-4184, new-binds-app-session-4257, ops-findings-filed, platform-sends-counted, machine-status-live-workers, dlf-lines-not-waits, dlf-budget-raises, dlf-only-safety-waits, dlf-scan-every-path, dlf-cut-refuses-open, dlf-setting-off-waits, dlf-merge-on-green, orv-start-review, orv-no-owner-wait, orv-safe-option, orv-checkin-revert, orv-checks-stay, task-start-record, ruled-test-close |
| SCAN-1 | aut-email-secrets(s), del9-pr-refuses, del9-merge-refuses, del9-scan-sites(k), del9-lane-part-no-path, set8-hooks, set8-local-setting-refused, machine-no-private, health-mail-env-named, perms-private-never-written, pr-body-no-home-3841, private-names-scoped, hook-count |
| SCAN-2 | aut-email-secrets(s), del9-pr-refuses, del9-merge-refuses, del9-scan-sites(k), del9-lane-part-no-path, set8-hooks, set8-local-setting-refused, machine-no-private, health-mail-env-named, perms-private-never-written, pr-body-no-home-3841, private-names-scoped, hook-count, cut-fails-checks, shard-fits-budget, cut-complete, skip-list-approved |
| SCAN-3 | aut-email-secrets(s), del9-pr-refuses, del9-merge-refuses, del9-scan-sites(k), del9-lane-part-no-path, set8-hooks, set8-local-setting-refused, machine-no-private, health-mail-env-named, perms-private-never-written, pr-body-no-home-3841, private-names-scoped, hook-count |

## Appendix D: goals

Found by grepping `.loop/goals` for the script names, the ids and the class words: 86 goal slugs mention them (slug only; no title or text from the goal files). Status is read from the local loop state when it exists: **running** checkin-hook-and-links (running), retire-p6-inventory (running); 45 done, 2 retired, 37 have no state file here (the state of those is not known from this worktree). The owner's six named goals (owner-pending-never-auto-2, v110-plan-ahead-owner-2, template-pictures, email-page, email-hourly, row-approval-names-change) are `not in this worktree's goals folder (as stated in the Notes, not verified here)`. `.loop/queue.md` holds the queue format only (no queued goal line here), so queued goals are not found by this worktree. The start review and every finding close of every goal depend on SAFE by construction, so `none found` elsewhere on this page never means no dependents.

| Status | Slugs |
|---|---|
| running | checkin-hook-and-links, retire-p6-inventory |
| retired | v110-lvl-retire-old-words-2, v110-plan-by-size |
| done | automation-email, delegation-records, delivery-prd, deployments-format, fix-5727-smoke-env-2, guards-null-report, issue-cleanup, loop-guards, monitoring-prd, narrow-rows, ops-chk-rewords, package-cap-3, package-hang, pc-path-trust, picture-spec-3, pods, readme-six, regrd20-trims, reply-hook, requirements-consolidate, setup-adopt-2, setup-sync, three-level-ops-reland, v110-board-note, v110-brief-r4, v110-cbs-asz, v110-console-package, v110-dlf-1, v110-gate-hygiene, v110-lvl-l1, v110-lvl-retire-old-words-3, v110-main-checks-green, v110-main-red, v110-make-room, v110-make-room-b, v110-one-review, v110-plan-by-size-2, v110-plan-line-words, v110-production-gate, v110-ruled-test-close-2, v110-session-budget-read, v110-spec-in-2, v110-task-start, v110-tasks, worker-push-guard |
| no state file | adoption, blockers-first, checkin-tidy, checkin-view, defects-a, full-auto-all, gap-wave1-small, goal-adopt, guard-fixes, health-fails-main, hook-stub-mark, hooks-once, hotfix-4892, lane-dll-init, lane-memory, machine-status, merge-private-lane-import, merge-unblock, migration-v1, monitoring-v1, ops-findings-v20, plan-red-team-core, private-required-checks, private-size-pc, refused-merge-not-done, regression-rows-set-grd, reply-deps-complete, review-findings, scripts-a, settings-render-windows, setup-machine-prd, token-diet, trim-delivery-a, trim-monitoring-19k, v110-board-views, v110-system-map-2, win-posix-rest |

