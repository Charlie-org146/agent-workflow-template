# Design: v120-goal-records

## Problem
Plan and review records are kept by worker habit only; an ETA that passes is a state in a run record that nothing marks as missed on the goal itself, and its stored figure can change with no owner record; two sessions can write one wiki or spec page. The `.review.txt.last` rotation (flow_steps.py `in_session` and `start`, flow.py `main`) overwrites an earlier reply.

## Approaches
A. New small modules at the existing gates. `records.py` (delivery): plan and review record checks, called from `guards.check_record` at record time; a `rotate()` helper that the three rotation sites call; the ETA mark and baseline check beside the existing "past the ETA" stop in dlf.py. `pagelock.py` (docs): one writer per page by an O_EXCL lock file in the git common dir, wrapped around each page write. Cost: two new files, about a dozen small edits. Risk: low; each edit sits at a place the repo already names.
B. A new ledger of records in decisions.py plus a service lock in lanekit.py. Cost: a larger change to files near their size caps. Risk: size rows red; a second ledger beside the run record.

## Chosen: A
Reason: the gates already exist; this adds the missing refusals without a second ledger, and keeps the standard library only (the Python `filelock` package and the O_EXCL pattern were weighed: O_EXCL needs no dependency; the lock must be re-entrant per process and never taken over silently, which O_EXCL plus a stored holder and time gives directly).

## What each done line needs
1. records.plan_record(slug, top): `.loop/goals/<slug>.plan.md` is tracked at HEAD, non-empty, names every done line number as `N.` at a line start or `done line N`; called for step `plan` with result done.
2. records.review_record: `.loop/goals/<slug>.review.md` tracked at HEAD with a PASS or FAIL word and a reason line; called for step `review` with result done. records.rotate(reply, slug): a review reply is never moved over an existing `.last` unless the review record is tracked at HEAD; otherwise refused with the fix. flow.py's rotation at a failed regression lane is not a review reply and keeps its behaviour.
3. dlf.py: past the ETA, mark `eta_missed` (time, spent, ETA) in the run record next to the existing wait; `eta_first` is stamped at the freeze and a run whose stored ETA minutes differ from it is refused (an extension goes through `--eta-extend` with an owner record, which is kept apart in eta_extend). The monitoring health rows list a goal with eta_missed and no owner choice.
4. pagelock.held(path): a lock file per page under the git common dir; a second holder is refused with the holder's name and time; same-process nesting is allowed; a lock older than the limit is named in the refusal, never removed silently; released on every exit path.
5. The standard package line.

## Open questions
- The ETA baseline cannot be stamped on this goal's own run record (frozen before the field existed); it is stamped at first sight by the tool, never by hand.
- The monitoring script gets a Touches addition for the health row (goal.py touches).
