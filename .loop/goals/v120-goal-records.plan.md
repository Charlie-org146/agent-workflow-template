# Plan record: v120-goal-records

## ETA note

The approved goal text states an ETA of 450 active minutes (estimate 360m plus a 25% margin). goal.py new does not take an ETA flag: during the freeze, `frozen_fields` in fit_budget.py calls the ETA estimator (`eta_new`, from the monitoring skill) with the done lines, the Touches list and the configured budget, and `fit.eta_line` printed the result, 305 active minutes (243m plus a 25% margin), into the freeze commit and the run record. The goal file line is restored to the approved 450 by the console's ruling. The run record's stored ETA still holds the tool's 305 figure; the ETA record work of this goal (done line 3) must keep the two from drifting silently.

## Plan

Claims checked against the code: guards.py `check_record` (record-time refusals), flow_steps.py `in_session` (line 37) and `start` (line 75) and flow.py `main` (line 184) rotate with `os.replace(reply, reply + ".last")`, dlf.py holds the "past the ETA" stop, fit_budget.py `frozen_fields` builds the frozen ETA, auto.py `eta_rows` holds the health rows (eta-missing, eta-extended, eta-overrun), layers.py `eta_sweep` already marks a goal's ETA missed in the ledger with a cause, and the docs scripts write pages at docs.py lines 159 and 373, prd.py lines 237, 291 and 303, render.py line 65 and milestones.py `save`. All exist. Already built, so only tested here: ETA marked missed in the ledger (eta-ledger row), an extension needs a covering owner record used once (eta-owner-record row). Built here: the baseline that makes a silent ETA edit visible and refused.

Build steps, in order:
1. records.py (delivery): `plan_record(top, slug, lines)` and `review_record(top, slug)`; both read the file from `git show HEAD:` so an uncommitted file does not count. `rotate(reply, top, slug)` replaces `os.replace(reply, reply + ".last")` at the three sites and refuses a review reply over an existing `.last` unless the review record is tracked at HEAD (REVIEW_UNRECORDED).
2. guards.py `check_record`: call records for steps plan and review when the result is done; refusal text with the fix and the code.
3. fit_budget.py `frozen_fields`: the stored ETA gets `first` = its frozen minutes. dlf.py: a stored ETA whose minutes differ from `first` is refused (ETA_EDITED). auto.py `eta_rows`: a new FAIL row `eta-edited` with its negative control. (Touches addition for skills/workflow-monitoring/scripts.)
4. pagelock.py (docs): `held(path)` context manager, a lock file per page in the git common dir, holder name and time, same-process nesting, a stale lock named, release on every exit path. Wrapped around the page writes in docs.py, prd.py, render.py and milestones.py `save`.
5. dev/toy/test-goal-records.py with cases for each done line; regression rows in .loop/regression.tsv, each seen red first (the check removed or the slip planted), each row also requiring the toy to exit with success.
6. docs: the Tests page and the Records wording in the docs the repo renders; regenerate only through the docs tool.

Test for each done line (regression row, seen red first, run on GitHub only):
- 1: records-plan-refused: a plan reply recorded with no committed plan record, or one missing a done line number, is refused; with it, accepted.
- 2: records-review-refused and records-review-rotate: a review recorded with no committed review record is refused; a second review begin over an existing `.review.txt.last` with the record uncommitted is refused and keeps the earlier text; with the record committed it is accepted.
- 3: eta-edited-refused: the stored ETA minutes edited away from `first` is refused by dlf and fails health; an extension with an owner record still works; eta-ledger and eta-owner-record rows stay green.
- 4: page-second-writer: a second writer is refused naming the holder; after release it passes; the same process nests; a stale lock is named, not removed.
- 5: the standard package line.

What could break: the rotation change touches the three step paths every goal uses (kept behind the review-reply test); the page lock wraps writes in files that other toys call (same-process nesting is allowed so they pass); size rows on files near their caps (the new code sits in new files).

Out of scope: read counts, the Touches line and search-and-adopt (goal G4) and defect tests and printed lines (goal G5); this goal reads their results only. The run record's stored ETA of 305 is with the console: no ETA command and no hand edit here. No Codex, no mend, nothing pushed.

Review changes folded in (plan-review and red-team):
- The record checks are a new rule in guards.py `RULES`, applied through `applies()`, so a goal started before the rule is exempt and noted, like every earlier rule.
- `plan_record` checks each done line number against the goal file's done lines at HEAD, not a fixed count.
- `pagelock.held` falls back to a `.writer` file beside the page when the page is not inside a git repository; the lock path is taken from the page's own repository.
- Rotation: only a review reply is guarded; the regression-lane reply rotation at flow.py line 184 keeps its behaviour.
- `first` is stamped only at the freeze (fit_budget `frozen_fields`); a goal whose record has no `first` is never refused.
- ETA drift (console ruling G3-1): the ETA check also compares the run record's ETA minutes with the ETA line of the committed goal file at HEAD. A mismatch shows on health as ETA_DRIFT with both figures; it is refused only at a stop (a step that stops anyway), never as a new stop of its own.

Files: skills/workflow-delivery/scripts/records.py, skills/workflow-delivery/scripts/guards.py, skills/workflow-delivery/scripts/flow_steps.py, skills/workflow-delivery/scripts/flow.py, skills/workflow-delivery/scripts/dlf.py, skills/workflow-delivery/scripts/fit_budget.py, skills/workflow-docs/scripts/pagelock.py, skills/workflow-docs/scripts/docs.py, skills/workflow-docs/scripts/prd.py, skills/workflow-docs/scripts/render.py, skills/workflow-docs/scripts/milestones.py, skills/workflow-monitoring/scripts/auto.py, dev/toy/test-goal-records.py, .loop/regression.tsv
Lines: 420
Gates: none
Classes: none
