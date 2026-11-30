# Plan v110-board-note (as revised at the current head, after build 575a65746, merge f383f075a and the toy change under C810)

Change the held note in `graph.ready` (graph.py:182) so it states only what the tool does with the slot cap: lane_limit sets how many lanes run at once, and 0 is unlimited. New text: `slots full (%d of %d); lane_limit sets how many lanes run at once (0 is unlimited)`. The prefix `slots full (n of n)` is kept, so board_lines.py, test-operate.sh and test-queue-view.py still match.

Why this text: an earlier draft added "free memory can also hold a start, and says so on its own line". The red-team recorded BREAK principle 1 (the note ignores `pair`; `memory_room(pair)` can differ) and reader points R (that claim is false when `memory_room` returns None) and C (shorter text, no new claim). The memory hold already prints its own WHY line, so the note makes no memory claim and there is no false line and no pair mismatch.

Files: skills/workflow-monitoring/scripts/graph.py, dev/toy/test-mem-start-line.py, .loop/regression.tsv, dev/toy/test-board-held.sh
Lines: 4
Gates: none
Classes: none

Ruling C522: Touches also include dev/toy/test-mem-start-line.py and .loop/regression.tsv. Exactly: toy line 87 condition asserts "lane_limit sets how many lanes run at once" and "0 is unlimited" and that "one heavy job" is absent; its message is "a goal held by full slots names the lane_limit capacity and that 0 is unlimited: %s". Row mem-start-line-held: third grep string becomes 'PASS: a goal held by full slots names the lane_limit capacity and that 0 is unlimited'; its criterion prose replaces "one heavy job at a time" with the note's true text ("lane_limit sets how many lanes run at once, and 0 is unlimited"). Nothing else in that row or file.

Four one-line edits: graph.py:182, test-mem-start-line.py:87, the mem-start-line-held row, test-board-held.sh:381.

Line 381 of dev/toy/test-board-held.sh, as built: test-board-held.sh does not still match the new note (its check asserts the whole old note with grep -qx, so held-all went red). The check "a pool entry with no run counts against parallel" now expects the whole line `slots full (1 of 1); lane_limit sets how many lanes run at once (0 is unlimited).` and still checks `free [q]`; nothing else in the toy changed. Approved by console C810 (token-only), with Touches widened via `goal.py touches --add` on operation-mac's TD3370.
