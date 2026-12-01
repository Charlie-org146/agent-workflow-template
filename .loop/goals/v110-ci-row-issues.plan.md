# Plan: v110-ci-row-issues (draft; reviews not yet run)

Files: skills/workflow-regression/scripts/lanes_cli.py, skills/workflow-regression/scripts/actions.py, skills/workflow-regression/scripts/actions_write.py, .github/workflows/regression.yml, dev/toy/test-ci-row-issues.sh, .loop/regression.tsv
Lines: 90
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
