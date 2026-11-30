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
