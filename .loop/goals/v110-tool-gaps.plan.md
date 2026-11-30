# Plan: v110-tool-gaps

Files: skills/workflow-delivery/scripts/goal.py
Files: skills/workflow-delivery/scripts/sizing.py
Files: skills/workflow-delivery/scripts/fit.py
Files: skills/workflow-docs/scripts/criteria.py
Files: skills/workflow-docs/scripts/criteria_spec.py
Files: skills/workflow-docs/scripts/docs.py
Files: skills/workflow-docs/scripts/render.py
Files: skills/workflow-docs/scripts/sections.py
Files: README.md
Files: docs/wiki/Home.md
Files: docs/wiki/Principles.md
Files: .loop/regression.tsv
Files: dev/toy/test-tool-gaps.py
Lines: 260
Gates: none
Classes: none

Revised after the reads (CEO, design, eng, red team all asked for changes; each fix below):
1. goal.py (task 19 already merged in #5971; merge main first, then edit :312 and :219 only): --touches action=append, default None; accept A,B and repeated flags, keep order, drop duplicates; new and queue share it. Toy: one flag, two flags, comma list, mix, none, queue.
2. sizing.py classes_of: Files entries are excluded from the class text (text_of); risky_paths still match the paths. Check the other caller fit.py (~:122) and fix it the same way. Toy: dev/toy/test-sysmap-publish.py not destructive; a destructive Classes line and "delete the file" still are.
3. criteria.py: reproduced by eng: revise ADOPT-1 on spec-ADOPT.md says no live requirement, because LINE (:39) matches only the old "- ID: **Unreviewed|Reviewed ..**" rows and sections() splits only on "##" (new pages use "###", "- **ID** (New)"). Cover LINE, sections and the Revisions format for both shapes. criteria.py has 644 bytes of headroom (20480 cap), so the new-shape code goes into a new module criteria_spec.py. "add" has no command in criteria.py today: the build reads done line 3's "add" as the add path inside revise/rewrite (new requirement row) and says so in the PR notes. Toy: old shape, new shape, page missing from main.
4. Stale figures: docs.py check calls the same render code as criteria.py render and compares generated cells; names each stale figure (page, ID, old, new). Order: append regression.tsv rows first, then re-render README/Home/Principles generated cells only. docs.py (835 bytes headroom) and render.py (1548): put the new check in a new function in an existing small module or criteria_spec.py if over. Toy: stale figure named; nothing else on the three pages changed.
5. Package line: package.py size caps checked, regression.tsv append-only, toy rows added.
