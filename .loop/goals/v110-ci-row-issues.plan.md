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
