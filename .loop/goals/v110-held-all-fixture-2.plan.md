# Plan: held-all's toy builds the workflow-setup branch it merges (attempt 2)

Cause: dev/toy/test-board-held.sh runs `setup.py --bare` with HOME=$T/home, which holds no ~/.workflow-loop/private-names, so
setup refuses (SETUP_PRIVATE_LIST, nothing written) and makes no workflow-setup branch; line 25's merge fails (9 FAILED on
8cf65b35b). With setup working one more check fails: line 380 expects the old graph.ready text.

Fix, two edits in dev/toy/test-board-held.sh only:
1. After `export USERPROFILE="$HOME"` add
   `mkdir -p "$HOME/.workflow-loop"; : > "$HOME/.workflow-loop/private-names"  # o675: an empty list passes the private-name scan`
2. Line 380 grep: OLD `grep -qx "full \[\] \[.slots full (1 of 1).\]" "$T/o"` becomes
   NEW `grep -qx "full \[\] \[.slots full (1 of 1); the tool allows lane_limit lanes at once; the operation runs one heavy job at a time.\]" "$T/o"`
   (graph.py:182's current text; still checks 'slots full (1 of 1)'; the `free [q]` half is unchanged).

Red first on bd34f676d, in an isolated clone with its own .git and HOME (TD1965): the toy fails with "merge: workflow-setup - not
something we can merge". Green after: no FAIL line. No check removed or weakened.

Files: dev/toy/test-board-held.sh
Lines: 3
Gates: none
Classes: none
