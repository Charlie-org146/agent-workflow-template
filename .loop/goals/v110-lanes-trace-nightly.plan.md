# Plan: v110-lanes-trace-nightly
Checked: completion.py has limits/limit/off_pr (L13-38); regression.py:241 filters shards and tree by off_pr; limits file line 4 is `lanes-trace 1800`; move-only and skip-list assertions need that numeric line (unchanged).
Files: skills/workflow-regression/scripts/completion.py, .loop/regression-limits.tsv, dev/toy/test-lanes-trace-nightly.py, .loop/regression.tsv
Lines: 40
Gates: none
Classes: none

## Build steps
1. dev/toy/test-lanes-trace-nightly.py (new): builds a toy repo root with the real regression-limits.tsv; asserts lanes-trace in completion.off_pr(root) (RED on main 8cf65b35b: run it first on a clean main checkout and record the FAIL), limit(root,"lanes-trace",200)==1800, the known line equals the main one, and off_pr minus lanes-trace equals the limits-file nightly set.
2. Run the toy on main 8cf65b35b and see it red; keep the output for the PR notes.
3. completion.py: NIGHTLY_ONLY = ("lanes-trace",) with a comment (owner C724); off_pr unions it into `listed`, protected rows still excepted. Docstring line updated. Size stays under cap (17,110 bytes now).
4. .loop/regression-limits.tsv: only line 4's reason cell (stale "runs on the PR shard"); keeps the word "provisional" first and the number 1800.
5. .loop/regression.tsv: one land row running the toy, for done lines 1-3.
## Tests
Toy red then green; test-move-only.py and test-skip-list.py unchanged and green; package line.
## Could break
Another toy that expects lanes-trace on a PR shard: grep and run reached rows only.
## Out of scope
Any other row; approved-row-changes.tsv; regression-known.tsv.
