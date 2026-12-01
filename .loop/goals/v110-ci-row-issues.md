# Main's full regression run on GitHub files and closes one issue per failing row (H, item 139)

- Slug: v110-ci-row-issues
- Review: one
- Touches: skills/workflow-regression/scripts/actions_write.py, .github/workflows/regression.yml, dev/toy/test-ci-row-issues.sh, skills/workflow-regression/scripts/lanes_cli.py, skills/workflow-regression/scripts/actions.py
- ETA: 305 active minutes (estimate 244m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given main's scheduled or push full run on GitHub, when a row fails, then one issue per failing row is opened or updated (with the regression marker, so CI can close it later), and a row that passes again gets its issue closed.
2. A pull request's run files no issue, and a local run without the live flag still files none (unchanged).
3. The filing uses only the workflow's own token, with issues: write on the main-branch job only, and no other permission added.
4. A toy shows the old workflow printing WOULD and filing nothing (seen red), and the fixed one filing through a fake gh.
5. The package, docs and test checks pass, and no test is loosened.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
