# Notes: v110-pr-reached-rows-3

Before qa: a fresh read-only reader (not the worker, no network) confirms for each of the 11 pin files that the moved pins are as strict as before (exact or whole-line where they were) and no other assertion changed. Its last line: 'VERDICT: pins: same strictness, nothing else changed' (or what isn't). Its output sha and last line go to operation-pc for top before the PR.

For the PR notes (carried):
- test-l1.py is red on this Windows checkout before any change of ours: two lines (committed workflow matches the pin; changed shard budget) are CRLF-consistent (pin() reads with newline=""); the others and a FileNotFoundError on a lvl-fixture issues.json were not isolated.
- test-level-words.py:857 ("one id with a 5-cell line ... keeping the sixth") fails before our change; not fixed here.
- Carried later, not task 23: the generated armed_land versus WF_SHA[4] gap; the untested QUICK-5 clause "all of them on the main commit before its promotion".
- The "What changed" line under spec-QUICK.md:28 names task 23 and owner item 145 (TD3011), not TD3006. L2 rows get proof only from main's full run after merge (ASK 148).
- A reached L1 set over the 45-minute shard cap is a visible red PR, not a cut; the escape is regression.py level <id> --test-level L2 or raising l1_minutes.
- lanes_cli.py :296-312 stays untouched; regression.yml's generation path stays unchanged.
- C520: the mutation reds (:556 extra word; 7797 and 9dba fixtures: one byte flipped; each sha dropped from WF_SHA) must FAIL before qa.

Merge of main 628199ddd (after #5999, v110-pointer-stale), local merge commit 0aba7cd74:
- Two files conflicted, both only because each side appended one row at the end: .loop/regression.tsv and .loop/regression-relevel.tsv. Resolution: both rows kept (pr-reached-rows, then pointer-stale), conflict markers removed, nothing else touched; `criteria.py render --tables` says TABLES OK. Nothing else conflicted; no generated file needed regenerating. .loop/config.json is untouched (skip-worktree, auto_approve false).
- None of the 11 pin files changed in the merge (main brought only the pointer-stale goal files, .loop/kept, regression-issues/relevel/runs/regression tsv rows, dev/toy/test-pointer-stale.py and three lines of skills/workflow-docs/scripts/docs.py), so the C434 verdict still stands.
- After the merge on this Windows PC: test-pr-reached ALL PASS, dev/package.py --static PASS (158 files), the C520 mutation reds all FAIL as required (clean runs 0 FAIL), and the qa lane (cover off: GHDIR) ran 33 of 782 rows, 13 passed, 7 failed, 13 not runnable; the same 7 rows (rows-pr-full, cut-complete, lvl-l1-cover, lvl-l1-queue, lvl-l1-flaky, lvl-l1-missed, lvl-l1-pin) fail at main 628199ddd itself on this box (Windows paths, CRLF, symlink), so the lane's reds equal the baseline's reds one by one; 749 rows are left to GitHub's runs and the post-merge main push run (QUICK-5).

Stale text left as main has it (TD3181; the two doc edits were reverted because both sit in frozen or paired text):
- skills/workflow-regression/scripts/regression_rows.py:92: the cmd_ids docstring still says "the id list of a pull request's full run"; a pull request no longer runs that list. cmd_ids is a moved body with a frozen hash in dev/toy/test-move-only.py, so any edit needs that hash moved.
- skills/workflow-delivery/scripts/sizing_rules.py:33: the full-test-run github form's "covers" text still says "every row but the local-only ones passes on GitHub for the exact head ..."; it must equal .loop/config.json's checks_by_size table (owner-only, dev/toy/test-sizing.sh:87-89) and the moved-body hashes of test-move-only.py, so it changes together with both.
- .loop/config.json's full-run text (owner-only) is stale for the same reason.

