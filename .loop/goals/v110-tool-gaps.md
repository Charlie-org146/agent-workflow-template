# Task 21 goal 2d (split approved under owner item 142; owner 'start 2 workers, Sonnet low, for 2b and 2d'): the tool-gap rows of the task 21 goal 2 carry list (sha256 b06d4f66...dea134), and only those.

- Slug: v110-tool-gaps
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-delivery, skills/workflow-docs, README.md, docs/wiki, dev/toy, .loop/regression-relevel.tsv
- ETA: 390 active minutes (estimate 312m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given goal.py new with --touches given more than once, then every one is kept.
2. Given a file name that holds a word of the destructive class (such as dev/toy/test-sysmap-publish.py), then sizing does not size the goal destructive for the name alone.
3. Given a spec page in the new shape, then criteria.py revise and add work on it, as they do on the old shape.
4. The flow-coverage figures in README, Home and Principles match a fresh criteria.py render, and docs.py check names a stale figure.
5. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

- Done line 4 is PARTIAL: "docs.py check names a stale figure only with DOCS_FIGURES=1; without it, it prints a NOTE that figures were not checked". Later goal: set DOCS_FIGURES=1 in CI's docs-check job (a workflow change, the owner's).
- Done line 3 "add": criteria.py had no add command; it is read as the add path inside revise/rewrite, shipped as `criteria.py add ID --page P --text T --owner-record R [--section --tags]` (ruled by operation-mac). A spec page has no Revisions table, so spec revise and add write no Revisions row (git history is the record).
- Build commits for items 2-4 came before the plan approval at size large; the plan was reread afterwards (3 plan reviews, 2 red-team passes on plan sha 3d49d5bf7161). The first four reads, on the unrevised plan, do not count.
- Stale pages with no true edit: pointer pages Autonomous-sizing, Cheap-checks, Checks-by-size, Deliver-first, Delivery, Documentation, Fast-checks, Integrations (for v110-console-package-other-5); How-to-use guides Cheap-checks, Deliver-first, Delivery, Fast-checks, Integrations (this change does not alter what they describe).
- sizing.py parse() reads only the first `Files:` line (filed as a deliver-first line, not fixed here).
- dev/toy/test-batch.sh: red on main 8cf65b35b with the same 7 FAIL lines as this branch ("add: a named batch heading holds goal lines", "add: a repeated slug is refused", "start: every goal ran ( )", "start: each goal runs in its own worktree", "status: one line a goal", "batch.py alone says how to start goal lines", "no-line-in-governor is a test named in the Tests"); not from this goal, carried (TD3238).
- Done line 3: read as criteria.py revise and append on a new-shape page (operation-top TD3272, DOC-2); append is now an alias of add with the same checks; row tools-spec-append (finding 2, closed by fix).
- dev/toy/test-tool-gaps.py: USERPROFILE beside HOME (CI toys-set-userprofile); approved by C751.
- set1-docs-format (CI): the figures NOTE prints only when README/Home/Principles hold a Confidence table (TD3296); known nit: the check uses docs/wiki, not a custom wiki_dir (informational NOTE only); render.py is 20,340 of 20,480 bytes, near its limit.
- tools-spec-add-ids: the case now adds ADOPT-77 so only IDS-REUSE can refuse, and checks the refusal is IDS-REUSE (TD3311/TD3314); approved by C775. Seven other rows seen red with code breaks. tables-prep-151 fails the same on main fd679d76f.
- docs check STALE on GitHub's merge view (TD3316-TD3318): docs.py counts page edits with --full-history, so a page edit TREESAME to main's is seen; no loosening (toy test-merge-stale.py lines 3-4, row tools-merge-stale); approved by C778; recorded by C779. docs.py 20,092 of 20,480 bytes.
