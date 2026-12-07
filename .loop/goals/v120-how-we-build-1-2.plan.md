# Plan: v120-how-we-build-1-2

Carried from the plan of goal v120-how-we-build-1 (rules 5 and 4, with their plan-review and red-team revisions). Rule 3 (touches commit, push check) is another goal's and is not here. Checked against the code: reads.bad_read (reads.py:22, called from goal_steps.py:120), reads.READ (reads.py:12), the goal TEMPLATE (proctree.py, one identical copy per skill, plus watch.py:48), fit_budget.frozen_fields (fit_budget.py:37; called from goal.py:244 and start_review.py:255), guards.cmd_touches (guards.py:425). All exist.

## Build steps
1. Toy first: dev/toy/test-how-we-build-1.py with the cases below, run on GitHub on the old code to see RED, then GREEN. It drives the real entry points in temporary git repos (`goal.py new`, `bad_read` through goal_steps), so RED is a missing refusal, not an AttributeError, and it exits with success.
2. Rule 5: a `- Searched:` line in the goal TEMPLATE (all copies); `goal.py new` gains `--searched TEXT`; one function `searched_missing(touches, field, base_ref)` in fit_budget.py returns the SEARCH_ADOPT_MISSING text; it runs at freeze (goal.py, start_review.py, the watch.py freeze path) and at plan accept, and `goal.py touches --add` re-runs it. A path counts as a built tool when it is a new file under skills/*/scripts/, scripts/ or .github/workflows/ and absent at the base ref; dev/toy tests do not. A Searched value of none, x or the template placeholder is refused. A missing base ref fails open with a NOTE line. A new marker `checks_from`, set in all three state constructors, gates rules 5 and 4 so goals in flight are not asked.
3. Rule 4: reads.py gets `COUNT = ^READ-COUNT: <n> of <m>$`. `bad_read` takes an optional `base` (the four-argument calls keep working) and returns a (code, text) pair, so goal_steps.py:121 prints READ_COUNT_MISMATCH instead of READ_LINE. The refusal fires when a done or skipped reply has a `READ: ... full` line and the count line is missing, n differs from m, or m differs from the real count; it runs with or without a CHECK row. The real count is the line count of `git diff --no-ext-diff --no-color <merge-base>..<head>`, read as bytes, decoded UTF-8 with replacement, split on newline only, the "No newline" marker lines counting as lines; the merge-base is of origin/<base> and the head, so main moving does not refuse a truthful reader. A count is accepted only when the head on the READ line is the branch HEAD at record time (an earlier head must be written `for <short>`); a `for <short>` line needs its own count line directly after it, several READ lines with one count line are refused; `0 of 0` is accepted for an empty diff. The reader prompt at flow_steps.py:135 asks for the READ-COUNT line. The refusal exits before record(), so a refused mark is never kept.
4. references/commands.md (CRLF kept): rows for the two refusal codes. Regression rows how-we-build-1-a and -b in .loop/regression.tsv, each with level, command, seen_red date and a Given/then description; rule 4 cases added to dev/toy/test-review-reads.py, and the existing toy cases that print READ lines are updated together.

## Test per done line (RED before, GREEN after)
1. how-we-build-1-a: a brief that adds a new script under skills/*/scripts/ with no Searched line -> SEARCH_ADOPT_MISSING; with the line -> accepted; a brief that builds no tool, or only a dev/toy test -> accepted.
2. how-we-build-1-b (in test-review-reads.py): `READ-COUNT: 120 of 400`, matching numbers with a wrong real count, no line, and an early-head `0 of 0` each -> READ_COUNT_MISMATCH; a matching mark at HEAD -> accepted.
3. The package line.

## What could break
Goals in flight with no Searched line or READ-COUNT (guarded by checks_from); toys that print READ lines (updated); the three TEMPLATE copies drifting (all edited together, byte-identical).

## Out of scope
Rule 3 and the push check; what a step declares or traces it read; the defect-test and printed-lines rules; any new git hook. The numbers are self-reported but must match the tool's own count: the docs say so, and do not claim it proves the diff was read.

## Notes
The freeze wrote ETA 265 (estimate 209m plus a 25% margin) through fit_budget.eta_line; the approved ETA 313 (250m plus 25%) was restored in the text commit.

## PENDING
PENDING: none.

Files: skills/workflow-delivery/scripts/goal.py, skills/workflow-delivery/scripts/fit_budget.py, skills/workflow-delivery/scripts/start_review.py, skills/workflow-delivery/scripts/reads.py, skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-delivery/scripts/flow_steps.py, skills/workflow-delivery/scripts/guards.py, skills/workflow-delivery/scripts/proctree.py, skills/workflow-monitoring/scripts/proctree.py, skills/workflow-regression/scripts/proctree.py, skills/workflow-monitoring/scripts/watch.py, skills/workflow-delivery/references/commands.md, dev/toy/test-review-reads.py, dev/toy/test-how-we-build-1.py, .loop/regression.tsv
Lines: 550
Gates: none
Classes: none
