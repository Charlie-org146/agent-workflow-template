# Unblock the wiki publish

- Slug: v110-wiki-publish-unblock-2
- Review: one
- Touches: scripts/public-origins.json, skills/workflow-release/scripts/wiki.py, skills/workflow-docs/scripts/docs.py, dev/toy/test-wiki-publish-quiet.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv
- ETA: 500 active minutes (estimate 399m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. scripts/public-origins.json gains exactly these 13 origins: https://code.claude.com, https://json-schema.org, https://kanbanguides.org, https://rust-lang.github.io, https://cucumber.io, https://www.openpolicyagent.org, https://docs.astral.sh, https://www.shellcheck.net, https://www.apm.org.uk, https://www.cia.gov, https://about.gitlab.com, https://docs.pytest.org, https://pytest-cov.readthedocs.io. No wiki page, requirement or Reference text changes. The docs audit on main then shows 0 DOC-19 LINKS findings.
2. docs.py publish applies the same spec.quiet that docs.py check applies, so the two routines.tsv FORMAT lines for routines on pointer pages no longer refuse publish; the cut gate and reviewer stay unchanged.
3. A toy case shows publish's audit lines quieted, red on main with its own FAIL line and green after, with no network, a minimal env from scratch (TD3581), and a separate clone for the red (TD3580). Its rule-7 diff goes to the console inbox before commit.
4. The docs and test checks pass, and existing tests and rows stay as they are, apart from rule-7-approved changes.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
