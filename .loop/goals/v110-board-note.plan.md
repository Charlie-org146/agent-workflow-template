# Plan v110-board-note (head 238a7c682)

Change the held note in `graph.ready` (graph.py:182) so it states only what the tool does with the slot cap: lane_limit sets how many lanes run at once, and 0 is unlimited. New text: `slots full (%d of %d); lane_limit sets how many lanes run at once (0 is unlimited)`. The prefix `slots full (n of n)` is kept, so board_lines.py, test-operate.sh and test-queue-view.py still match. Correction: test-board-held.sh does NOT still match: its line asserts the whole old note with grep -qx, so held-all goes RED on the new text (shown RED then GREEN in a git archive copy with its own HOME); the toy's expected text changes to the new note once the console's token record allows it (Touches widened by operation-mac, TD3370).

Why this text: an earlier draft added "free memory can also hold a start, and says so on its own line". The red-team recorded BREAK principle 1 (the note ignores `pair`; `memory_room(pair)` can differ) and reader points R (that claim is false when `memory_room` returns None) and C (shorter text, no new claim). The memory hold already prints its own WHY line, so the note makes no memory claim and there is no false line and no pair mismatch.

Files: skills/workflow-monitoring/scripts/graph.py, dev/toy/test-mem-start-line.py, .loop/regression.tsv
Lines: 3
Gates: none
Classes: none

Ruling C522: Touches also include dev/toy/test-mem-start-line.py and .loop/regression.tsv. Exactly: toy line 87 condition asserts "lane_limit sets how many lanes run at once" and "0 is unlimited" and that "one heavy job" is absent; its message is "a goal held by full slots names the lane_limit capacity and that 0 is unlimited: %s". Row mem-start-line-held: third grep string becomes 'PASS: a goal held by full slots names the lane_limit capacity and that 0 is unlimited'; its criterion prose replaces "one heavy job at a time" with the note's true text ("lane_limit sets how many lanes run at once, and 0 is unlimited"). Nothing else in that row or file.
