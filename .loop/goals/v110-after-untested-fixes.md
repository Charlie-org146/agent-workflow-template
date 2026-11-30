# Task 21 goal 2b (split approved under owner item 142; owner o1215-turn 'start 2 workers, Sonnet low, for 2b and 2d'): the red-row rows of the task 21 goal 2 carry list (sha256 b06d4f66...dea134), and only those.

- Slug: v110-after-untested-fixes
- Review: one
- Touches: .loop/regression.tsv, skills, dev, docs, .loop/regression-known.tsv
- ETA: 540 active minutes (estimate 429m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Every row red on main's full run at 14437c760 (run 46200263921) that is not on the known list, together with task 21 goal 1's 54-row red list, is fixed red first, or named with its reason as a later goal.
2. reg2-wording either has its requirement text on a spec page or is removed with its reason, before the v1.1.0 cut.
3. package-rows-tracked is off .loop/regression-known.tsv.
4. Each docs audit REWRITE or UNTESTED line from goal 1's promote rows (TD2922) is fixed or named.
5. Main ends green: the full GitHub run, the local skips run and the docs check.
6. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

Goal 2b of task 21: the red rows of main's full run. Done line 5 is PARTIAL; done line 2 is UNMET (named below).

Fixed here (red alone before, green after; rows run through the runner's row environment):
- gap-floor-default-3 (fc5b4657b): the toy's reader list names memline.py, where the 3 GB floor moved; the >=7 literals and ==3 assertion are unchanged.
- hands-off-fallback, grd2-limits-in-settings, grd2-time-stop (a1a9ed565): the hands-off stub gains wait=False and budget-enforce enters its second temp dir. Both toy edits match the code, not loosening.
- no-done-line-refused, scripts-no-hang, home-guard-catches-leak (afd3c8caf, DEL-10): the one-line no-prompt guard in console_rules.py, memline.py, regression_rows.py, autorelease_gate.py and promote_settings.py.
- skill-size-116 (fe41991cd): regression.py holds path_of as an identical copy of runs.py's; size-139 and size-141 pass.
- rows-pr-full (34c7ff14e): the row greps the toy's current QUICK-5 line (a PR that changes any file runs its shard with no budget), the stronger behaviour, not a loosening. Its docs case reads green once the docs are fresh.
- aut-email-file (ad6d9cef0, console C602): the schedule check pins push to branches: [main] in place of the old no-push clause; a new control (a push to branches: [dev]) fails as intended.
- task-first-3 (0ad1abb50): the toy sets LOOP_MEMLINE_GAP=0.
- package-rows-tracked: comes off the known list; it PASSES on main's full CI run 46319356113 (shard 4). A worktree run of the toy's head line fails locally: pre-existing, carried as a later item (TD3075).

Waiting rows, each against its owner (done line 5 PARTIAL):
- publish-tables-regen: #5999 (docs.py:203, generated pages are never checked once feature_pages is empty).
- held-all: goal 2f (v110-board-note removes the graph.py text).
- settings-default-row, settings-overridden, settings-reference-fresh: goal 2e (C333, settings.py base default).
- release-hold-red, release-fix-pr-releases: RETIRED (console C607; the hold step was removed on purpose by 14437c760; red protection is PROMOTE_RED), pinned by the new test-promote.py openissue case and row promote-openissue (seen red on a planted break). dev/toy/test-release-hold.py is deleted. docs/wiki/Tests.md (generated) still lists the two retired ids and lacks promote-openissue: it waits with publish-tables-regen for #5999, then a docs-tool re-render.
- lvl-l1-cover, lvl-l1-pin, lvl-table-refused, lvl-l1-select, cover-claim, cover-lane, cut-fails-checks: "2b-2", after goal 2a.
- defect-4115-lane-control: a confirmed flake (alone: pass 259 s, pass 257 s, fail 335 s).
- reg2-wording (done line 2 UNMET): the row stays EXACTLY as on main (reading docs/wiki/Regression.md) and stays on the known list (top's C609 ruling). Putting REG-2's text on docs/wiki/spec-FEAT.md breaks SPEC_PAGE_HASH and SPEC_SECTION_ORDER, and no row checks FEAT-6's current text. Later goal (carried): a FEAT-6 test row on spec-FEAT.md, then retire reg2-wording with its reason.

Not changed on purpose: .loop/routines.tsv and .loop/docs.tsv (the two FORMAT Runbook lines are pre-existing); the TD2922 REWRITE lines and the UNTESTED lines are not fixed here and are named as later work; DEL-10 is a requirement id, not a row id; size-140 stays on the known list.
Docs: true edits only where behaviour changed; the guard lines and toy edits change no documented behaviour; STALE lines naming these scripts are pointer pages against v110-console-package-other-5.
Red-team record: B1 of red-team B was recorded as an R line because it names no principle number. The plan step's CHECK lines were first recorded over older plan versions; five fresh reads on the final plan (sha 02b3292916b1, head 740540b07) followed.
- publish-tables-regen: waits for 2b-2 (the docs.py:203, render.py:98 and toy edits were reverted by new revert commits, top's TD3124). Tests.md is left unrendered.
- Found defect: main's Tests page is stale since task 2; the gate that hides it is docs.py:203. Fixed in 2b-2 with the tests.py features() spec-page fix and the Tests.md re-render.
- STALE How-to-use-Documentation: a pointer page, named against v110-console-package-other-5.
Ruled test closes (console records, tokens only):
- finding 8 (dev/toy/test-automation-email.sh): C698; pin + negative control, row aut-email-push-main seen red.
- finding 14 (dev/toy/test-promote.py): C699; openissue negative control, case and row in one commit (af8f57490), row promote-openissue seen red.
- finding 16 (dev/toy/test-release-hold.py, retired): C700; no other row names it; pinned by promote-openissue.
- finding 10 (dev/toy/test-gap-wave1.py): C701; pin: lanes_cli keeps no floor; row gap-floor-default-3 seen red.
- finding 12 (dev/toy/test-hands-off.py): C702; pin: the stub matches replan.memory_hold(cfg, wait); row hands-off-fallback seen red.
- finding 18 (dev/toy/test-task-first-3.py): C703; pin: LOOP_MEMLINE_GAP=0 reaches memline; row task-first-3 seen red.
Red-team follow-ups (console ASK 216):
- dev/toy/test-budget-enforce.py: the added os.chdir(tmp) line only moves the test into its live temp dir; approved by C706.
- rows-pr-full: its Given states the current rule (any changed file runs with no budget; QUICK-5, o1180); approved by C707.
- dev/toy/approved-row-changes.tsv: exactly 5 lines added (release-hold-red, release-fix-pr-releases, gap-floor-default-3, hands-off-fallback, rows-pr-full); approved by C708. tasks-rows-only-added and board-views-rows-add-only were red before and green after.
- task-first and task-first-4: accepted for this PR only by C709, on the condition that their CI failure on the pushed head is the cover or timeout line (not an assertion) and the task-first-3 row passes. Alone they pass on main 25586bdbb and on ecc69818b.
- task-first and task-first-4: C712 replaces C709's condition: each counts only if it fails by timeout or LEFT, or fails the same way (same row and line) on main's last run; task-first-3 must pass.
- sysmarks.py: DEL-10 guard added (one line after import sys, from main's system map), cleared by operation-mac; scripts-no-hang failed on it in try 2.
