# Plan: v110-pr-reached-rows-3

Files: .loop/regression.tsv, skills/workflow-regression/scripts/lanes_cli.py, .github/workflows/regression-pr.yml, dev/toy/test-local-schedule.sh, docs/wiki/spec-QUICK.md, skills/workflow-delivery/scripts/cover.py, dev/toy/test-cover.sh, dev/toy/test-cover-pr.sh, dev/toy/test-cover-lane.sh, dev/toy/test-cut-complete.py, dev/toy/test-github-tests.py, dev/toy/test-l1-pr.py, dev/toy/test-l1.py, dev/toy/test-level-words.py, dev/toy/test-shard-balance.py, dev/toy/test-shard-budget.py, skills/workflow-delivery/scripts/sizing_rules.py, dev/toy/test-pr-reached.py, .loop/regression-relevel.tsv, docs/wiki/Tests.md, dev/toy/regression-pr-every-row.fixture.txt, dev/toy/regression-pr-every-row-9dba.fixture.txt
Lines: 220
Gates: none
Classes: a test loosened or deleted

## Checked against the code
- NARROW and workflow() are in lanes_cli.py (NARROW :153-193; IDS line :191, R line :192, B=-1 :193; the write of regression-pr.yml near :318 keeps its @LEVELS@ replace). @LEVELS@ is level_words.pr_target (L1 on an armed table, nightly when unarmed).
- cmd_run in regression.py: tiers.target picks the level rows, --tier goal narrows to reached rows (tiers.plan; with no lane record it falls back to merge_base, so `fetch-depth: 0` must stay), and a shard run without --ids drops completion.off_pr rows. L1 = completion.at_level (L0, L1, plus security/private rows).
- The generated regression-pr.yml has the jobs shard (timeout-minutes 45, the numbered shards and the `tree` matrix entry), affected (8) and small (5), all with fetch-depth: 0. cutgate.miss prints "missed: <cause>" and "slowest rows:" when a run finishes over l1_minutes; a job killed at its cap prints nothing.
- cover.py: WF_SHA at :32 (four shas), PLAN heredoc at :38, pinned() at :83-91, select() at :137.
- lanes_cli.py :296-312 (the regression.yml push-exclusion patch) is not touched; regression.yml's generation path is not changed.

## Build, in order (two commits)
Commit 1:
1. New toy dev/toy/test-pr-reached.py with its row in .loop/regression.tsv (and the relevel entry), seen failing first. Scratch repo (lvl-armed, an existing yml with our header, an untagged L2 row): a change reaching one L0, one L1 and one L2 row; run the generated shard and tree lines: L0 and L1 run, L2 doesn't (line 1). The generated yml has no `ids --but-skips`, its WHOLE first comment line is pinned (exact text), `timeout-minutes: 45` on the shard job and `fetch-depth: 0` on all three jobs are pinned (line 2). Feed cutgate over-goal finished times: "missed:" and the three slowest rows print, and a CUT or SEL-only row fails; a job killed at the cap is a red job by its timeout line (line 3). regression.yml is byte-equal to main's generator output (line 5).
2. lanes_cli.py NARROW: drop the IDS line; R="... run @LEVELS@ --reuse --tier goal"; keep B=-1; do not restore the documents-only exit; line 1 names the reached rows, written out before the red-first run, avoiding the strings schedule:, tags:, GH_TOKEN, secrets. and issue (test-local-schedule.sh's negative grep). `ids --but-skips` stays as a command.
3. Regenerate regression-pr.yml with `regression.py workflow`. Capture the CURRENT committed yml first as dev/toy/regression-pr-every-row.fixture.txt (sha 77972d73, from 71ee5f1bb) and the 70793f3c9 yml as dev/toy/regression-pr-every-row-9dba.fixture.txt (sha 9dba8a9f); verify both shas before regenerating.
4. test-local-schedule.sh: only terms 19 and 20 change, to grep -qxF whole lines of the generated runner lines (line 4). The unarmed toy repo keeps every other term; an armed repo adds a case for the `run L1` line; the old `run nightly` pin stays. Any new term (the numbered-shard run line) is stated as an addition.
Commit 2:
5. cover.py: WF_SHA keeps 533f, 19b5, 9dba, 7797 and gains the sha of the regenerated yml (five). select() claims only rows the pull request really runs: tiers.plan's L1 set (its PLAN heredoc) less off_pr, skips, draft and covered rows, filtered explicitly in cover.py; on an unarmed table (generated line `run nightly`) it claims nothing. Fix its docstrings and the full-run text in sizing_rules.py. .loop/config.json's full-run text is owner-only: report it stale.
   - test-pr-reached asserts: the claimed set equals the rows `run L1 --tier goal` runs for a mapped change, an unmapped change and a deleted path; an unreached row and a reached L2 row are not claimed; armed, unarmed, off_pr and skips each have a case.
6. Move the pins of the toys in start items 1 to 12 (o356, code 7e3db9), each OLD -> NEW as reported to operation-pc, same strictness, nothing else:
   - test-l1.py:233 OLD ("a changed shard budget", reviewed.replace("B=866", "B=867")) NEW ("a changed shard budget", reviewed.replace("B=-1", "B=866")).
   - test-level-words.py :553 and :555 (whole-line pins of `run L1 --reuse --tier goal` armed and `run nightly --reuse --tier goal` unarmed, each with an `ids --but-skips` negative; the dropped `--tier goal not in plain_land` clause is replaced by the stricter positive pin), :556 (armed equals unarmed except the level word), :562 and :581-582 (four shas to five, 77972d73c18a9235c1a3774cd88e68494871e095 kept as the fourth), :563 (the committed yml runs `run L1 --reuse --tier goal` and has no `ids --but-skips`), :583 (same assertion, label only), plus two added fixture checks: sha(fixture) equals the WF_SHA entry and cover.pinned(fixture) is true, for 7797 and 9dba.
   - the other pin files (local-schedule, cut-complete, l1-pr, shard-balance, shard-budget, github-tests, cover.sh, cover-pr.sh, cover-lane.sh) are checked by a mechanical grep first: pure string swaps only; a pin that is not a pure swap is reported, not edited. test-tree-first.py and test-cut-fails.py read the generated text: run them and report; test-promote.py runs for line 5.
7. spec-QUICK.md (QUICK-5 owner-approved, item 145): replace :27 with "A machine runs only the tests GitHub can't run: the rows in the skips list that the change reaches, before the pull request, and all of them on the main commit before its promotion. A pull request's GitHub run runs only the rows the change reaches at L0 and L1 (not L2); every other test, L2 included, is proven by the full GitHub run on that exact commit, before the promotion to production."; add a "What changed" line under :28 naming task 23 and owner item 145 (the o1186 line stays); rows :60-61 stay word for word, plus one new PR-run test row ("Given a change that reaches one L0 row, one L1 row and one L2 row, when its pull request runs, then the L0 and L1 rows run and the L2 row does not; the L2 row is proven by the full GitHub run on the exact commit before the promotion."); the metric row :49 is unchanged; the :60 reword drafted for the owner is NOT applied (C521). Re-render Tests.md.

## Done line to test
1, 2, 3, 5: test-pr-reached. 4: test-local-schedule.sh's row.

## Could break
- A gap in the reach map skips a row on the pull request; main's full run catches it before promotion. L2 rows get proof only from main's full run after merge (ASK 148); a green pull request run never means every row passed.
- A reached L1 set that passes the 45-minute cap is a visible red PR, not a cut (B=-1 stays). The escape is the one in cutgate's message: move the slowest row to L2 or raise l1_minutes.
- A PR whose base regression-pr.yml is an old text stays covered (old shas kept for one cycle); later edits to the generated yml switch the cover off until WF_SHA gains the new sha.

## Out of scope
regression.yml and its generation path (lanes_cli.py :296-312), promotion, relevelling rows, cutgate's behaviour, the merge-queue job, the row-:60 reword, .loop/config.json, the carried-later items in the notes.

## Before qa
A fresh read-only reader checks the C434 pins (see notes); the C520 mutation reds must FAIL before qa (see notes).
