# Task 16 (owner o1186, o1188), goal 1, The production branch and the promotion gate: main is staging; a production branch moves only by a promotion that needs a green full GitHub run on the exact commit and a green local run of the skips rows.

- Slug: v110-production-gate
- Review: one
- Touches: .github/workflows, skills/workflow-release/scripts, skills/workflow-delivery/scripts, skills/workflow-regression/scripts, skills/workflow-monitoring/scripts, .loop/config.json, .loop/regression.tsv, dev/toy, docs/wiki, .loop/goals
- ETA: 1485 active minutes (estimate 1185m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given the repo, then a production branch exists, cut from main's current head, and only the release workflow can move it. Today's cut on every merge to main is off.
2. Given a pull request into main that fails lint, the docs check, the private-name scan or a size limit, then its merge is refused and names the check.
3. Given a pull request that passes those four, then it merges into main with no test run, through the merge queue (QUEUE-1).
4. Given a push to main that skips the quick checks (a hook skipped), then the same checks run again in GitHub Actions and the push is flagged (GUARD-3).
5. Given the loop reads its settings, then the template's own loop runs main, and adopting repos run production.
6. Given a main commit with a green full GitHub run on that exact commit (every row but the skips list) and a green local run of the skips rows, when a promotion runs, then production moves to exactly that commit, and the record keeps the commit, the run and the skips RESULT line.
7. Given the full run is red, pending or missing for that commit, then the promotion refuses with PROMOTE_RED, PROMOTE_PENDING or PROMOTE_MISSING. These code names are my proposal.
8. Given the skips run is red or missing, then it refuses with PROMOTE_SKIPS_RED or PROMOTE_SKIPS_MISSING.
9. Given a commit that is not on main, a cherry-pick, or a direct commit to production, then it refuses with PROMOTE_NOT_MAIN, and production's ruleset refuses the push as well.
10. Given a run for one commit and a promotion of another, then it refuses with PROMOTE_SHA_MISMATCH.
11. Given the promotion that completes a milestone, then it also tags production and publishes the GitHub Release (RLS-4).
12. Given 5 goals on main that are not on production (a setting), then a promotion is started at once. Small batches, often.
13. Each of lines 6 to 10 has a regression row, seen red on a planted break, then green, with a fake gh and no live GitHub call.
14. Branch protection on main and production is **your** setting step. The goal writes the exact settings and a health row that fails, naming the setting, while one is missing.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
