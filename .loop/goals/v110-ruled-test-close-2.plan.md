Files: skills/workflow-delivery/scripts/outcomes.py, skills/workflow-delivery/scripts/goal.py, dev/toy/test-ruled-test-close.py, .loop/regression.tsv
Lines: 140
Gates: none
Classes: a test loosened or deleted (the fix path for one path-matched class; no assertion weakened)

# Plan
1. outcomes.py proven_fix (~l.237-250): split `left`. Any class other than "a test loosened or deleted" left -> old refusal word for word. Only the test class left -> require --record: it must be found in the ledger (owner rows via auth.owner_rows; console C-records from the console record store), and its text must name this slug and one of the finding's files. Each missing part gets its own refusal (no --record / id not in ledger / record does not name goal / record does not name file / reader's last line not VERDICT: FIXED). Existing row, red-run and reader checks keep running.
2. close() (~l.267-290): signature gains record=""; proof gains "record", recorded by decisions.add.
3. cmd_close + goal.py l.320: --record argument.
4. Toy dev/toy/test-ruled-test-close.py, own HOME, isolated clone, no --live: owner-record and console-record closes; refusals for no id, unknown id, record naming another goal or file, reader not FIXED; another path-matched class still refuses. Red first on old code; regression.tsv row with recorded red run.
5. Standard package line. Touches to add: skills/workflow-delivery/scripts, dev/toy.
Overlap: #5998 edits settle() ~l.113; my hunks l.237-250 and l.267-290 are far away. Merge main first at build; re-merge when #5998 lands; name hunks in PR notes. Open point: where console C-records are stored and how to read them; confirm before build.

