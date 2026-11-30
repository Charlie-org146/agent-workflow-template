# Plan: v110-tool-gaps

Files: skills/workflow-delivery/scripts/goal.py, skills/workflow-delivery/scripts/sizing.py, skills/workflow-delivery/scripts/fit.py, skills/workflow-docs/scripts/criteria_spec.py, skills/workflow-docs/scripts/milestones.py, skills/workflow-docs/scripts/render.py, skills/workflow-docs/scripts/sections.py, README.md, docs/wiki/Home.md, docs/wiki/Principles.md, .loop/regression.tsv, .loop/regression-relevel.tsv, dev/toy/test-tool-gaps.py
Lines: 230
Gates: none
Classes: none

State: items 2, 3 and 4 are built and committed (d663cfbf5); item 1 (goal.py) is held until v110-task-start merges. criteria.py and docs.py are NOT edited (criteria.py is at its size cap; docs.py belongs to v110-pointer-stale).
1. goal.py (held): --touches action=append, default None, in goal.py :312 and :219 only; accept A,B and repeated flags, keep order, drop duplicates; new and queue share it. Toy: one flag, two flags, comma list, mix, none, queue.
2. sizing.py text_of drops file names; fit.py :122 passes the goal text only to classes_of. risky_paths still judges paths. sizing.py :246 passes empty text and paths, no change. sizing_rules.py untouched.
3. C362: criteria_spec.py (new, criteria.py is at the cap) holds revise and add for the spec-*.md shape; milestones.py calls it when no old-shape row has the ID, and registers a new `add ID --page P --text T --owner-record R [--section --tags]`. "add" in done line 3 is read as this add path. milestones.py has 71 bytes left under the cap: nothing more goes in.
4. TD2939: sections.py caches the main-run read; render.py refresh runs fresh in check mode and names stale Confidence figures with their IDs, so docs.py check (unedited) names them. README, Home, Principles re-rendered, generated cells only. Risk: figures follow main's latest full run and can go stale after a later run.
5. Package line: dev/package.py --static, the package-rows-tracked toy, docs.py check, four regression rows (appended with regression.py add; regression-relevel.tsv gets its four appended lines from the tool).
Not fixed here: sizing.py parse() reads only the first Files: line (filed by operation-mac as a deliver-first line).
