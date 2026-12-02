# Plan: v110-ci-row-issues (revised after the 3 plan reviews; red team next)

Files: skills/workflow-regression/scripts/lanes_cli.py, skills/workflow-regression/scripts/actions.py, skills/workflow-regression/scripts/actions_write.py, .github/workflows/regression.yml, dev/toy/test-ci-row-issues.sh, .loop/regression.tsv, dev/toy/test-pr-reached.py, dev/toy/test-local-schedule.sh
Lines: 110
Gates: none
Classes: a test added

## Build, in order
1. Toy dev/toy/test-ci-row-issues.sh and its regression.tsv row, seen failing first: with the current generator, a failing row on a push run prints WOULD and a fake gh sees no issue call; a PR-style run and a local run without --live file none.
2. lanes_cli.workflow(): delete the push-dry patch (the `event_name != 'push'` replace); `L` stays `ref == main && '--live'`.
3. actions.render(): workflow-level `permissions: contents: read`; the regression job gets `contents: read, issues: write, pull-requests: read`; nothing else added.
4. Regenerate regression.yml with regression.py workflow; check the diff is only L and permissions.
5. Move any toy pin of the push-dry text (none found by grep beyond lanes_cli.py and actions.py); loosen nothing.

## Done line to test
1, 4: the toy (fake gh: failing row opens, repeat updates, passing row closes). 2: the toy's PR and local cases. 3: the toy greps the generated permissions.

## Could break
16 shards file at once: the existing duplicate closer handles it. More gh calls on every push.

## Out of scope
regression-pr.yml, promotion, the PR runner, row levels.

## PENDING
- Touches must also name lanes_cli.py and actions.py (the real edit sites); actions_write.py needs no edit.

## Revised after the plan reviews (ceo, design, eng)
- Permissions (operation C1211): only narrowing. Workflow level becomes `contents: read`; the `regression` job gets `contents: read, issues: write, pull-requests: read` (what it had); the `summary` job keeps its own block; matrix-smoke stays with none. Any new permission, a grant on the PR job or a secret STOPS and goes to operation-pc. The toy asserts the generated permissions blocks exactly.
- "The main-branch job" is the `regression` job: its `L` (ref == main) gates --live; the toy substitutes `L` itself since it cannot evaluate `${{ }}`.
- Pins that must move, not be deleted: dev/toy/test-pr-reached.py case `main` (lines ~232-245: regression.yml and the lanes_cli span equal main's; docstring line 13, header line 12), its row `pr-reached-rows` wording at .loop/regression.tsv:827 ("the push patch"), and dev/toy/test-local-schedule.sh:247's byte compare with reg1.yml (regenerate). Checked as passing unchanged: test-automation-email.sh:778, test-ci-target.sh:49, test-regression.sh:138. Step 5 above ("none found") is superseded.
- Size: actions.py is 20813 bytes (over the 20480 cap); the render() edit must remove at least what it adds, checked by the size gate before the build. lanes_cli.py shrinks.
- Race: 16 shards each own their rows (REGRESSION_SHARD n/16), so one row's issue is touched by one shard; a concurrent first-failure duplicate is tolerated and closed by the next run's duplicate closer; the toy covers the closer. A failed issue read prints "none changed" and files nothing.
- CEO point: dry pushes came from task 16 goal 1 (o1189, o1191, o1192). Done line 1 reverses that and operation's C1211 puts the files inside the approved page; the PR notes state the reversal and that promotion reads the issues.
- actions_write.py needs no edit (frozen Touches name it only).

## Revised after red team 1 (B1, B2, B3)
- B1: actions.py is 20450 LF bytes, cap 20480 (package.py:335: size >= 20480 fails). The job-level block adds about 84 bytes and the workflow level frees about 38, a net of about +46: 16 over. The build trims at least 80 bytes of comment text in actions.py (longest `#` comments first, none from a pinned or generated line) in the same commit, and runs the package size check before the commit. If it cannot, it stops and reports.
- B2: the change moves `issues: write` from workflow level to the `regression` job; it adds none. A workflow_dispatch from another branch had `issues: write` before and still files nothing: `L` needs ref == main. The toy asserts exactly the three permission blocks (workflow: contents read; regression: contents read, issues write, pull-requests read; summary unchanged).
- B3: matrix-smoke narrows to `contents: read` through the workflow level. The toy asserts it has no permissions block and no step that calls gh issue or the API; if it needs more, STOP and report to operation-pc (no widening).
- Check the other `WOULD open` hits in dev/toy (test-regression-issues.py and others) before the build: pins of the dry text are moved, never deleted.
- Checked the WOULD-open hits: only test-regression-issues.py:173 concerns regression issues and it is a local run without --live (unchanged); the rest are health, codex, milestones or machine-local previews, unrelated to the push patch.
