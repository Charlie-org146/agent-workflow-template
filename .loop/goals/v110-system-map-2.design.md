# Design: v110-system-map-2 (task 18 goal 3, owner o1095, restarted per o330; release v1.1.0)

## Problem
Home shows two figures (docs/wiki/system-design-by-*.svg) that dev/system-design.py rebuilds from README counts, not from a map of the features. The goal needs a map file naming systems and placing each feature page in one box, one generated picture per system with an arrow per flow, a docs check that names a page in no box or two, and a mark on a feature while an open goal changes it, gone at the next docs publish after the goal merges, with no model call and no pull request. The owner ruled (o330): no wiki token, no workflow, no routine, no runner; marks update at the next normal docs publish.

## What the code shows (checked at 11a5f30a6; reused from the retired v110-system-map, 51d838e39)
- Home's generated parts are written by skills/workflow-docs/scripts/render.py (`refresh`) and checked by docs.py `cmd_check`; publish is docs.py `cmd_publish`, run by the merge session (merge.py, wiki.py publish from a clean checkout of origin/<base>) or by hand. docs.py is 18,990 and render.py 18,822 LF bytes; the package rule is 20,480 (GRD-20 sets no 19,000 cap), so new logic goes in a new module sysmap.py.
- A goal record has no feature field; the goal file's `Touches:` line and origin's `loop/*` branches say which goals are open and what they change; `.loop/tasks/*.md` name each task and list its goals.
- Marks change often and cannot be committed to main without a pull request, so they live only in the published wiki copy.
- Task 2's 34 spec pages (docs/wiki/spec-<PREFIX>.md, branch loop/v110-spec-in-2) are not on main yet.

## Approaches
1. A new sysmap.py in skills/workflow-docs: map file `.loop/system-map.tsv`, a render of one SVG per system and a Home block (unmarked on main), a check that covers all feature pages and spec pages, check-mode freshness, and a marks step called from `cmd_publish` that adds the marks to the wiki copy only. Cost: one new file and three small hooks. Risk: the hooks sit in files near the size rule; marks lag until the next publish (the owner's wording).
2. Draw the marks in main's Home by a refresh commit per goal change. Rejected: it needs a pull request per change, against done line 4.

## Chosen: 1
It ships in skills/, runs inside the check and the publish, and keeps dynamic marks out of main.

## What each done line needs
1. Map file, render, Home block, a toy that edits the map file and sees the output change with nothing typed by hand.
2. The check over feature pages and spec pages, naming the page.
3. The marks step at publish (open goals from the origin `loop/*` branches, Touches normalized, the task from `.loop/tasks`), a toy with a fake origin: the mark shows while the branch is open and is gone at the first publish after the branch is merged or deleted; the same marks returned for the board.
4. A toy that records every git subcommand and every program the refresh and publish start: no gh, no model, no push to an origin branch.
5. The full `python3 dev/package.py` run.

## Open questions
- The owner's five systems and the placement of the 34 pages (a deliver-first line shown in the PR for change); box wording and flows likewise.
- The board's call of the marks function is outside the Touches (skills/workflow-monitoring).
- Task 2's pages are not on main: the build waits and re-checks.
