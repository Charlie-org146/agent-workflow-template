# Task 21 goal 2f (split from task 21 goal 2 under owner item 142; row from owner item 150, '0, item 150', TD3030/TD3032): the board note at graph.py:182 stops saying the operation runs one heavy job at a time.

- Slug: v110-board-note
- Review: one
- Touches: skills/workflow-monitoring/scripts/graph.py, dev/toy/test-mem-start-line.py, .loop/regression.tsv, dev/toy/test-board-held.sh, dev/toy/approved-row-changes.tsv
- ETA: 255 active minutes (estimate 203m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given the board or check-in is drawn, then the note from graph.py no longer says the operation runs one heavy job at a time, and what it says instead matches lane_limit and the memory start line as the tool applies them.
2. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

The slots-full note at graph.py:182 now reads "slots full (%d of %d); lane_limit sets how many lanes run at once (0 is unlimited)". It no longer says the operation runs one heavy job at a time, and it makes no memory claim: the memory hold prints its own line (single and pair mode shown in the qa record from toy dev/toy/test-mem-start-line.py, 0 failed). Toy line 87 and row mem-start-line-held changed together (C522, console, under o1120); the toy also asserts "one heavy job" is gone.

Plan reads: plan.txt CHECK lines "plan-review one-round 1" and "red-team one-pass-no-rerun 1" are reads #1 (a068b658a13f76d57) and #2 (a23cd828bd284fa18) of the older plan. Of the plan as it stands (sha ff6f9fc8e2ee9e4807abb21f27f18d81aaa66b18): #7 a1d52f4fc494704e4 plan-review pass; #6 af427d82709d460c2 red-team no breaks (the mis-tagged read #5 a835e7c101a43c6b0 printed three B lines that said "no break"); the 3-pass plan-review at head 1c41792bb: CEO pass, design pass, eng "fix needed".

The eng finding: the plan sentence that test-board-held.sh still matches was wrong (line 380 uses grep -qx). It does not affect the built code: that toy prints the same 9 FAILED on main 6b3684d2e, on 238a7c682 and on this branch. The plan was left as is.

Leak readers a5f7a0545e8796f8f and ae7d98af8881cf57d: diff and messages clean; hits only in commit author metadata, the same identity as main. Build gate: recorded as dev/package.py --static, PASS 157 files. docs.py check --own lists 8 stale pointer pages (Autonomous-sizing, Cheap-checks, Check-in-and-board, Checks-by-size, Deliver-first, Monitoring, Operation, Task-first); they hold only "moved to" lines, so no edit is truthful; deliver-first line v110-console-package-other-5; goal v110-pointer-stale fixes it and the merge waits for it.

Findings and records: findings 4 (.loop/regression.tsv) and 6 (dev/toy/test-mem-start-line.py), both "a test loosened or deleted", were closed at f383f075a: 6 not-taken (C805; the toy assertion follows graph.ready's new text and is stricter), 4 by fix (C805; row mem-start-line-held, a fresh reader answered VERDICT: FIXED). Record: C599/C805; form: C580. Earlier ruling C522 (console, under o1120) approved the two test changes. The toy line "a lane at 26% free and swap 50% runs" flaked once under real swap near 97% and passed at about 75%; it is unrelated to the changed line 87.

C810 (console, token-only, "APPROVES v110-board-note dev/toy/test-board-held.sh"): line 381 of dev/toy/test-board-held.sh changed only in its expected text, to the new held message `slots full (1 of 1); lane_limit sets how many lanes run at once (0 is unlimited).`; it still checks "slots full (1 of 1)" and keeps the "free [q]" half; nothing else in the toy changed. Seen RED first (old line vs the new message: "1 FAILED") and then GREEN ("ALL PASS") in a git archive copy with its own HOME. The plan's sentence that this toy still matched was wrong and is corrected in the plan file.
