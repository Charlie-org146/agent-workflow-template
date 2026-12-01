# Plan: v110-after-untested-fixes (task 21 goal 2b), final consolidated edit

Source of truth for the red list: main run 46319356113 (head 6b3684d2e) has 27 FAIL names (DEL-10 is a requirement id, not a row id; the runner refuses it). 21 of the 44 FAILs of run 46200263921 still fail there; 23 do not; 6 FAIL only on the later run. Goal 1's 54-row list is merged by name into the same table (dedup by row id). Triage output lives in the side-session notes folder.

## Steps (in order)
1. Triage, dry, no --live, rows alone via `regression.py run --ids`, memory floor respected: row, pass/fail alone, first cause line, cause group. A row that passes alone is recorded as "passes alone, fails on CI" and rerun inside a full lane at step 9.
2. Fix per cause group in the narrowest file; assertions stay as they are. A fix in any file outside the Files list needs operation-mac's clearance first.
3. reg2-wording (owner-approved safety item 1; operation-mac's ruling: the page text is the row's OWN asserted wording). Put the `### REG-2` heading, the fixed phrase "Every test is listed in one fixed format, grouped by feature" and the r1 table line `| r1 | 2026-11-10 | Test format ...` where the row reads it. The row greps docs/wiki/Regression.md, which today holds only "REG-2: moved to FEAT-6"; the requirement itself sits on docs/wiki/spec-FEAT.md. If the row needs the text on spec-FEAT.md instead, or the page would need ANY text other than the row's own wording, or the docs check refuses it: STOP, ask operation-mac, the owner decides. Editing the row's command is an edit of an existing row and needs row-named clearance. Done when the row passes alone and the docs check passes.
4. package-rows-tracked (owner-approved safety item 2). Condition: it PASSES on main run 46319356113 (shard 4, "PASS package-rows-tracked") and passes locally. Then remove its line from .loop/regression-known.tsv and cite that run id in the PR notes. No assertion is weakened. If a later run shows it failing, the line stays and done line 3 is reported to operation-mac as a conflict with the evidence.
5. ls-narrow-triggers (TD2940). dev/toy/test-local-schedule.sh line 249 already asserts shard 45, and the row passes locally and on the later runs, so the expected outcome is NO edit. Evidence that decides: the row passes alone at this head. If it fails alone, find the real cause; never move an assertion toward the current output.
6. TD2922: rewrite the descriptions (column 6) of promote-red, promote-skips, promote-not-main and promote-sha-mismatch in .loop/regression.tsv as one "Given ..., when ..., then ..." each (cleared by operation-mac for these four rows only; check commands unchanged). The two routines.tsv FORMAT Runbook lines are pre-existing: named in the PR notes, not edited.
7. regression.tsv: appends only otherwise. If another branch's regression.tsv edit lands first, rebase and re-run the rows I touched.
8. Every red row ends fixed or named. The PR notes (goal file "## PR notes", written by the goal's own tool) carry the table: fixed rows, later-goal rows each with its reason, and the dedup count. B1 of the red team was recorded as an R line because it names no principle number; the PR notes say so. The PR notes also state that the plan step's CHECK lines were first recorded over older plan versions, and give the final reads.
9. Proof, exact commands: the full GitHub run on the PR head (partial runs are called partial); `python3 skills/workflow-regression/scripts/regression.py run` for the local skips run, dry; `python3 skills/workflow-docs/scripts/docs.py check`; the package line by the package gate at the build's own step. Rows that passed alone are rerun in the full lane. "Main ends green" is shown by the full run on the PR head and, after merge, by the first full run on main, named by run id in the PR notes.

Fallback: if triage shows more than 10 distinct cause groups, I stop after step 1 and send operation-mac the table so the rest is split into later goals (named), rather than overrunning.

## Files (edit)
.loop/regression.tsv
.loop/regression-known.tsv
docs/wiki/Regression.md
dev/toy/test-local-schedule.sh
Anything else after triage only with operation-mac's clearance. Not touched: .loop/routines.tsv, .loop/docs.tsv, task files, flow.json.
Lines: 120 for these files; the fixes by cause group are not yet sized and are added after triage.
Gates: none
Classes: none

## Overlap (git diff --name-only origin/main...branch)
v110-ci-issue-filing: .loop/regression.tsv (appends only by 2a), .loop/regression-relevel.tsv, skills/workflow-regression, regression.yml. v110-task-start: .loop/regression.tsv (appends), docs/wiki/Tests.md, skills/workflow-delivery. v110-gate-hygiene: none. Cleared by operation-mac: regression.tsv appends and the four promote rows.

## ETA
The goal's 540 active minutes was set before triage. Truthful state: 27 FAIL names, about half already red alone, cause groups unknown until triage ends. I give no new figure before the table; I will send operation-mac one then.
