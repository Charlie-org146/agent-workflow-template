# Task 18 goal 3, The map and the spec on Home (owner o1095, restarted per o330): one generated map for each system the repo's map file names, and a mark on each feature an open goal is changing (BOARD-6).

- Slug: v110-system-map-2
- Review: one
- Touches: skills/workflow-docs, docs/wiki, dev/toy, .loop/regression.tsv, .loop/system-map.tsv
- ETA: 285 active minutes (estimate 228m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a map file that names two systems, when Home is generated, then it shows one map for each, with a box for each feature the file places there and an arrow for each flow it lists, and no part of the picture is typed by hand.
2. Given a feature page that is in no box, or in two, when the docs check runs, then it fails and names the page.
3. Given an open goal recorded as changing a feature, when Home refreshes, then that feature's box and its line in Home's list show the goal and its task, and the mark is gone at the next docs publish after the goal merges.
4. The refresh makes no model call and opens no pull request.
5. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

1. Run `python3 skills/workflow-docs/scripts/sysmap.py check`.
   Expect: it prints nothing and exits 0 (every spec page is in exactly one box of each system).
2. Delete one `box` row of the `by-feature` system from `.loop/system-map.tsv`, then run the same command.
   Expect: it prints a STALE line naming that spec page and the system `by-feature`, and exits 1. Then run `git checkout .loop/system-map.tsv`.
3. Run `python3 skills/workflow-docs/scripts/sysmap.py write`, then open `docs/wiki/system-design-by-feature.svg` and `docs/wiki/system-design-by-principle.svg` in a browser.
   Expect: nothing is written (the files are current); each picture shows boxes in lanes, one per spec page, with arrows between boxes that cross no other box; `docs/wiki/Home.md` shows both pictures and a "Features by system" list.
4. Run `python3 skills/workflow-docs/scripts/docs.py publish --dry-run`.
   Expect: it lists what it would write and pushes nothing; `docs/wiki/Home.md` in your checkout still has no marks.
