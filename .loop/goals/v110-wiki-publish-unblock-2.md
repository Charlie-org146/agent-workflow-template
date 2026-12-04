# Unblock the wiki publish

- Slug: v110-wiki-publish-unblock-2
- Review: one
- Touches: scripts/public-origins.json, skills/workflow-release/scripts/wiki.py, skills/workflow-docs/scripts/docs.py, dev/toy/test-wiki-publish-quiet.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv, .loop/kept/v110-wiki-publish-unblock-2.tsv
- ETA: 500 active minutes (estimate 399m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. scripts/public-origins.json gains exactly these 13 origins: https://code.claude.com, https://json-schema.org, https://kanbanguides.org, https://rust-lang.github.io, https://cucumber.io, https://www.openpolicyagent.org, https://docs.astral.sh, https://www.shellcheck.net, https://www.apm.org.uk, https://www.cia.gov, https://about.gitlab.com, https://docs.pytest.org, https://pytest-cov.readthedocs.io. No wiki page, requirement or Reference text changes. The docs audit on main then shows 0 DOC-19 LINKS findings.
2. docs.py publish applies the same spec.quiet that docs.py check applies, so the two routines.tsv FORMAT lines for routines on pointer pages no longer refuse publish; the cut gate and reviewer stay unchanged.
3. A toy case shows publish's audit lines quieted, red on main with its own FAIL line and green after, with no network, a minimal env from scratch (TD3581), and a separate clone for the red (TD3580). Its rule-7 diff goes to the console inbox before commit.
4. The docs and test checks pass, and existing tests and rows stay as they are, apart from rule-7-approved changes.

## Verify by hand

1. Run `python3 dev/toy/test-wiki-publish-quiet.py`.
   Expect: it prints ALL PASS (5 PASS lines): publish no longer reports the two routines.tsv lines or refuses on them, release.docs_trouble still reports them, and a routine not on a pointer page still refuses publish.
2. Run `python3 -c "import json;print(len(json.load(open('scripts/public-origins.json'))['origins']))"`.
   Expect: it prints 21 (8 before, 13 added).
3. Run `python3 skills/workflow-docs/scripts/docs.py check`.
   Expect: it prints DOCS OK.

## PR notes

- docs.py publish now applies the same spec.quiet that docs.py check applies (one line, before its "REFUSED: fix the pages above first." check). It drops only the LINKS lines on spec pages and the routines.tsv FORMAT lines for routines on pointer pages; every other finding still refuses publish. The cut gate, the reviewer and release.docs_trouble are unchanged (the toy shows release.docs_trouble still reports the two lines).
- Callers of docs.py publish, from a grep of skills and dev for "docs.py ... publish", "publish --dry-run", "publish --adopt" and the "publish" argument: wiki.py publish (wiki.py line 179: it runs docs.py publish as a subprocess in a clean checkout of origin/<base> after the merge; this is how the merging publish gets through: with the quiet it no longer refuses on the two routines lines, the way the merge of #6064 recorded a wiki_error); toys that run it or its dry run: test-docs.sh, test-migration.sh, test-sysmap-check.py, test-sysmap-publish.py, test-sysmap-noai.py, test-sysmap-logs.py, test-settings-table.sh, test-merge-where.py (through wiki.py); toys that mention publish through the wiki flows: test-wiki.sh, test-wiki-images.sh, test-delivery-release.sh; test-tool-gaps.py checks a NOTE does not refuse publish; text only: skills/workflow-docs/SKILL.md, skills/workflow-setup/SKILL.md, skills/workflow-docs/references/commands.md, sysmarks.py, sysmap.py, render.py, enforce.py (the MIG_WIKI_STALE fix text).
- The 13 origins added to scripts/public-origins.json are exactly the done line's (the last is https://pytest-cov.readthedocs.io).
- Existing toys, same minimal environment, last line printed on a clean copy of main 0304a4be7 and on this branch: test-migration.sh "77 FAILED" and "77 FAILED"; test-delivery-release.sh "2 FAILED" and "2 FAILED"; test-wiki-images.sh and test-docs.sh print an empty last line on both; test-wiki.sh exits 1 with no output on main (and on the branch); test-sysmap-logs.py passes on the branch. No toy passes on main and fails on the branch.
