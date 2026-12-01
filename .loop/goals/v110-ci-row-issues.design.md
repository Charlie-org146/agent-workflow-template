# Design: v110-ci-row-issues

## Problem
Main's full regression run on GitHub is dry on pushes: `lanes_cli.workflow()` (the patch near line 308) rewrites the generated `regression.yml` so `L` is `--live` only when `github.event_name != 'push'`. A failing row on a push run prints `WOULD open or update the issue` (runs.sync_issues) and files nothing; only the schedule and dispatch runs file. Done line 1 wants push runs to file and close too.

## Approaches
1. Drop the push exclusion: delete the `event_name != 'push'` patch in `lanes_cli.workflow()` (and the matching `regression.yml` text), so `L` is `--live` on main for push, schedule and dispatch. Cost: small. Risk: 16 shards each run `sync_issues` on a push, so duplicate-issue races (the existing "close duplicate" code covers it) and more gh calls.
2. Keep pushes dry and add one separate filing job after the shards that reads their results. Cost: large (artifacts, a new job). Risk: new job, new permission surface.

## Chosen
Approach 1: it reuses the existing marker, the duplicate closer and the pass-again close. Move `issues: write` from the workflow level to the main-branch regression job only in `actions.render`, keeping `contents: read` and `pull-requests: read` and adding nothing else; PR runs are unaffected because regression.yml has no pull_request trigger and regression-pr.yml has none of the issue code.

## Per done line
1. Remove the push patch (lanes_cli.py), regenerate regression.yml; the toy fakes gh and runs a failing then passing row under a push event.
2. `L` still needs `ref == main`; a local run without `--live` stays dry (test-regression.sh pins it; unchanged).
3. render(): job-level `permissions: contents: read, issues: write, pull-requests: read`; workflow level `permissions: contents: read`.
4. New toy dev/toy/test-ci-row-issues.sh: old text prints WOULD (seen red), new text files through a fake gh.
5. No pin loosened: any toy pinning the push-dry text is moved, not deleted.

## Open
- The frozen Touches name only actions_write.py, but the real edits are lanes_cli.py (push patch) and actions.py (render). Operation must add both, plus the toy and regression.yml.
- Is a race of 16 shards filing the same issue acceptable? The existing duplicate closer says yes.
