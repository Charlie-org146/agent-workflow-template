# Task 21 goal 2b (split approved under owner item 142; owner o1215-turn 'start 2 workers, Sonnet low, for 2b and 2d'): the red-row rows of the task 21 goal 2 carry list (sha256 b06d4f66...dea134), and only those.

- Slug: v110-after-untested-fixes
- Review: one
- Touches: .loop/regression.tsv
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
