Files: skills/workflow-delivery/scripts/outcomes.py, skills/workflow-delivery/scripts/goal.py, dev/toy/test-ruled-test-close.py, .loop/regression.tsv
Lines: 200
Gates: none
Classes: a test loosened or deleted (the fix path for one path-matched class; no assertion weakened)

# Plan
1. outcomes.py proven_fix (~l.237-250): split `left`. Any class other than "a test loosened or deleted" left -> old refusal word for word. Only the test class left -> require --record: it must be found in the ledger (owner rows via auto.owner_rows (skills/workflow-monitoring/scripts/auto.py, imported as notify.py:252 does); console C-records from the console record store), and its text must name this slug and one of the finding's files. Each missing part gets its own refusal (no --record / id not in ledger / record does not name goal / record does not name file / reader's last line not VERDICT: FIXED). Existing row, red-run and reader checks keep running.
2. close() (~l.267-290): signature gains record=""; proof gains "record", recorded by decisions.add.
3. cmd_close + goal.py l.320: --record argument.
4. Toy dev/toy/test-ruled-test-close.py, own HOME, isolated clone, no --live: owner-record and console-record closes; refusals for no id, unknown id, record naming another goal or file, reader not FIXED; another path-matched class still refuses. Red first on old code; regression.tsv row with recorded red run.
5. Standard package line. Touches to add: skills/workflow-delivery/scripts, dev/toy.
Overlap: #5998 edits settle() ~l.113; my hunks l.237-250 and l.267-290 are far away. Merge main first at build; re-merge when #5998 lands; name hunks in PR notes. Open point: where console C-records are stored and how to read them; confirm before build.


## Revision (after plan reads of 828620cd4, all three B1)
- B1: no console Cnnn store exists in the repo or .git/loop (only .git/loop/owner-words.tsv, ids oNNN, 5 tab fields: id, stamp, who, JSON text, ids list). Build the oNNNN path now. The Cnnn reader is HELD until operation-mac names the store: --record accepts shape ^(o\d+|C\d+)$; a C id is refused for now with "console record store not available yet". Done line 1's console half stays open and is named in the PR notes.
- The ledger record must name the slug (exact match: ids column member, or text boundary regex (?<![\w-])slug(?![\w-]); the old slug is a prefix of this one) and each named file in its text. Delegated top rows count if they name goal and file, as the ledger stands.
- Compare left == {safety_scan.TESTS}; any other class left -> old refusal word for word. Refusals name each missing part separately, record before reader: no --record / bad shape / id not in ledger / names another goal / names no file of the finding / reader not VERDICT: FIXED.
- Toy copies dev/toy/test-one-review-findings.py setup (throwaway repo, own HOME); asserts decision carries record=<id>; line-3 case with another path class, old text unchanged; regression row with # windows: ok and # reads: headers, red via regression.py red <id> --break <restore old outcomes.py>. A later edit of the file reopens the finding (note, inherent).
- Honest note: the first plan record carried CHECK lines before any read ran; PR notes say so and paste the real verdicts.
