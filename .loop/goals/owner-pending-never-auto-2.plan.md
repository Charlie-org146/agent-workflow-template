# Plan: owner-pending-never-auto-2

Design: `.loop/goals/owner-pending-never-auto-2.design.md` (approach 1, one gate at the top of `dlf.autoapprove`).
Files: skills/workflow-delivery/scripts/dlf.py, dev/toy/test-owner-pending-never-auto.py, .loop/regression.tsv
Lines: about 90
Gates: none
Classes: none

## Claims checked against the code

- `dlf.autoapprove(g, state, pending, step, cfg, result, why)` exists (dlf.py:321). `goal_steps.record` calls it first for every wait
  (`auto = wait and dlf.autoapprove(...)`, goal_steps.py:~58); False falls to `state["flow"][step] = "pending"`, the held path.
- It returns `cfg.get("auto_approve") is True or plan_ahead(...)` when `choices` is None (deliver-first off), else `choices(...)`, which calls `settle`;
  a one-review goal goes `dlf.settle` -> `outcomes.settle`, which classes by safety words only, so an owner-question lands in "other" and continues.
- `dlf.settle` is called only from `choices` and `fit.py:212` (a red-team break, not a PENDING), so one gate in `autoapprove` covers every PENDING path.
- `classify` already returns "unclassifiable" for a plan/choice stop with no paths, so a non-one-review goal with no touches is held today;
  a one-review goal never asks `classify`, so it is the one place an unplaceable PENDING is taken as "other".
- `outcomes.py` needs no change; it stays in the Touches only as a superset.

## Build steps

1. Toy first (`dev/toy/test-owner-pending-never-auto.py`, `# windows: ok`, same shape as test-dlf-wire.py: real `dlf.autoapprove` on a throwaway repo,
   a state with `touches`, deliver-first on, `auto_approve` false). Cases, written to FAIL on today's code:
   - the live form `the owner decides whether X must also appear in Y or whether Z is enough` as a PENDING item: not approved, with deliver-first on,
     with the goal one-review, and with `auto_approve` true; no `| choice |` line is filed for it;
   - each phrase of the list: `the owner decides`, `owner's call`, `needs the owner`, `up to the owner`, `for the owner to pick`, `the call is the owner's`;
   - one owner item among plain items holds the whole step (all items must pass);
   - the held step leaves the item text in `goal_steps` pending state (the existing `state["flow"][step] == "pending"` path), checked through `goal.py record`
     on the throwaway repo so the owner's queue sees it.
2. Done line 2 cases: a PENDING `classify` cannot place (one-review goal, empty `touches`) is held; the same text on a goal with touches and no owner words is taken.
3. Done line 3 cases (negative controls): `continue with the next file`, `pick a name`, and an item that mentions the owner without asking them
   (`the owner approved this earlier`) are still taken exactly as today.
4. In `dlf.py` add `OWNER = re.compile(...)` and `def owner_call(items)` (returns the first item that names the owner as the decider, or ""), and an `unplaced(g, state, items)`
   test that is True for a one-review goal when `classify("choice", item, paths=state.get("touches") or ())` is "unclassifiable".
   Put both at the top of `autoapprove`: `if owner_call(items) or unplaced(...): return False`. `items` is `pending or [why] * (result == "pending")`, as `choices` gets it.
5. Regression row `owner-pending-never-auto` (level land, `python3 dev/toy/test-owner-pending-never-auto.py`, goal `OPN-1`) seen red on main first and green after
   (`regression.py red --break`), plus the package and suite line (done line 4).

## The phrase list (folded: B1 to B6 of the read of head 4b2173c43)

The gate is a fail-closed rule, not a decide-word list: an item is held when it names the owner going forward, with `owners?(?:'s)?` as a whole word not followed by `.`, `:` or `_` (so `owner.py`, `owner:` and `owners` do not fire).
The one pass-through is an item that only reports a past owner act: `owner (approved|said|decided|confirmed|answered|chose)` or `(approved|decided|confirmed) by the owner`. The toy pins the live form, `owner's call`, `needs the owner`, `up to the owner`, `ask the owner`, `defer to the owner`, `the owner should confirm`, `owner prefers`, `owner to sign off`, `whether the owner is happy with`, a long gap (`the owner, after reading both files, picks`), and the controls `the owner approved this earlier`, `edit owner.py`, `owner: field`, `owners`, `call the helper`, `pick a name`, `approve it`.
The one list left is the past-act exception; a past-tense wording missed there fails closed (held), never open.

Folded fixes:
- B3: the gate tests each item and also the joined text of all items, so a decision split over continuation lines is caught.
- B4: the items tested are `pending + [why]` when the result is pending (why is tested even with PENDING lines), not `pending or [why]`.
- B5: done line 2 is the one place today's code takes an unplaceable PENDING as "other": a one-review goal (outcomes.settle never asks classify), so `unplaced` is for one-review goals only and is red on today's code there; it deliberately holds what such a goal took before, as the done line says. It reads one_review the same way `dlf.settle` does (the runs/<slug>.json copy, falling back to the state), so both copies agree; the toy sets both.
- B6: toy cases add deliver-first off with `auto_approve` true, and `plan_ahead` (step plan), each held for an owner item and still taken for `approve it` (test-dlf-wire.py:141 stays true).

Second-read folds (read of head 895a052d9, plan blob 13cfe21fe: B1 to B5):
- B1: the owner word is excluded only when a `.` is followed by a word character (`owner.py`) or `_` follows; `:` and a sentence-final `.` do NOT exclude (`Ask the owner: ...`, `needs the owner.` are held). The toy pins both trailing-period and colon forms.
- B2: the past-act exception drops the `(approved|decided|confirmed) by the owner` form; only `owner (approved|said|decided|confirmed|answered|chose)` stays, and it applies only to an item with no forward word (`to be`, `must`, `needs`, `should`, `whether`, `decides`, `call`, `pick`, `choose`, `confirm`) left over once the past-act phrase is removed. A mixed item (`the owner approved A; the owner decides B`) is held; `to be decided by the owner` is held.
- B3: the exception is evaluated per item. The joined text is tested only for the forward match, never excused by the exception; one past-act item cannot excuse another item.
- B4: `unplaced` reads exactly what `dlf.settle` reads: the `runs/<slug>.json` `one_review` (a missing or unreadable file means not one-review, no state fallback), and calls `classify("choice", item, paths=state touches, diff=g.fit.branch_diff(g))`, the inputs `choices` passes.
- B5: `unplaced` runs only on the deliver-first-on path (after `setting(...)[0]` is true), where `choices` would run; with deliver-first off, `auto_approve` true or `plan_ahead` it is not applied, so those PENDINGs behave as today. The owner-word rule still applies on every path (done line 1). The toy adds a one-review, empty-touches, deliver-first-off, `auto_approve` true plain PENDING that is still taken.

Third-read folds (read of head 67d0f159b, plan blob 93221627d: findings 1 to 6; these supersede every earlier line where they differ, including step 4):
- 1 HIGH: after the past-act phrase is removed from an item, the item is held if ANY owner word remains (the forward-word list is dropped). So `the owner approved A; the owner wants B first`, `... owner to sign off on B` and `... ask the owner about B` are held. The toy pins all three and `to be decided by the owner`.
- 2 MED: the joined-text test is the same full per-item rule (owner word, then the past-act exception that removes the phrase and holds if an owner word remains) applied to the joined string; it never excuses an item the per-item test held, and a past-act item joined with an owner-decides item is held because an owner word remains. A lone `the owner approved this earlier` is taken both alone and joined.
- 3 MED: `unplaced` treats a `branch_diff` of None as NOT unplaced (an unreadable diff must not hold a plain one-review PENDING; today outcomes.settle never asks classify). It calls `classify` with the diff only when `branch_diff` returned text. The toy's throwaway repo has an `origin/main` so the diff reads, and one case has none: still taken.
- 4 LOW (named build rule BR-1): step 4 now reads: add `OWNER`, `owner_call(items)` and `unplaced(g, state, items)` in dlf.py; `autoapprove` first builds `items = pending + [why] * (result == "pending")`, returns False when `owner_call(items)` (any path); then, only where deliver-first is on, returns False when `unplaced(...)`; the rest is unchanged. The build edits step 4's text to match.
- 5 LOW (BR-2): the toy pins `to be decided by the owner` and the mixed past-act items, as above.
- 6 LOW (BR-3): the goal_steps call is at goal_steps.py:52; the build uses that line in its notes.

Fourth-read folds (read of head 209457b29, plan blob 7e3eeb2b6: findings 1 to 6; these supersede earlier lines):
- 1 MED: the owner word is `owner(?:'s)?` (no plural `s`), case-insensitive. `owners` does NOT fire and stays a taken control; the regex drops `s?`.
- 2 MED: `owner: field` is an expected HOLD (a `:` never excludes), not a control; the controls are `edit owner.py` (a `.` then a word character), `owners` and `owner-pending-never-auto-2` / `--owner-record` (a following `-` excludes, so slugs and flags are taken). The toy pins the hold and each control.
- 3 LOW (BR-5): the regex is case-insensitive and a `-` right after or before `owner` excludes it, as in 2.
- 4 LOW (BR-6): in the toy, the one-review unplaced case needs a READABLE EMPTY `branch_diff` (a throwaway branch equal to `origin/main`) with empty touches, since classify only says unclassifiable when cls, paths and diff are all empty; the taken controls use touches or a non-empty diff.
- 5 LOW (BR-7): `unplaced` and `dlf.settle` read `one_review` through ONE shared helper in dlf.py so the two reads cannot drift.
- 6 LOW (BR-8): the toy adds an owner word in `why` beside a plain PENDING line (B4), and a `STEP: done` reply with an owner PENDING line through `goal_steps.record`, held by the `if wait:` branch.
- BR-4 (from operation, not a read finding): the owner-word set also covers second-person asks PENDING lines use: `your call`, `you decide`, `for you`, `yours to`, `item for the owner`; so `your call on B` is held. The toy pins each, plus a control that a plain `for you` inside a path or name is not asked (the build checks it by name).

Fifth-read folds (read of head a3c83eb0e, plan blob a4829d68d: findings 1 to 8; these supersede every earlier line, BR-5 included):
- 1 HIGH: the hyphen exclusion is narrowed. `owner` is excluded only inside a flag or slug token: a `--owner...` flag, or `owner` followed by hyphen words ending in a number (`owner-pending-never-auto-2`). So `owner-only call`, `owner-level decision` and `owner-decides X` are HELD; the toy pins each hold and the two excluded forms. BR-5 reads this way.
- 2 MED: done line 2 is applied on every path, not only the deliver-first-on one. `unplaced(g, state, items)` is true for any goal when `classify("choice", item, paths=touches, diff=branch_diff)` is "unclassifiable" (no class, no paths and an empty diff; a None diff is still NOT unplaced). `autoapprove` returns False on it before the `choices is None` branch. This supersedes second-read B5 and the toy's earlier "still taken" case: an unplaceable PENDING under deliver-first off with `auto_approve` true, or `plan_ahead`, is now held, as done line 2 says; a placeable plain PENDING stays taken on those paths. The build runs every existing dlf toy first and reports to operation any case that now holds (BR-9).
- 3 MED: the past-act exception applies only when the item is wholly a past owner act: after the phrase is removed no owner word AND none of `whether`, `or`, `pick`, `decid`, `choose`, `confirm`, `:`, `?` remain. `the owner decided: pick A or B`, `the owner said to wait, then decide whether X` and `the owner decided whether X or Z` are held. The toy pins them. The claim that a missed past wording fails closed is now true.
- 4 LOW (BR-10): the build rewrites plan lines 41 and 42 to the folded rules (owner word `owner(?:'s)?` case-insensitive, `owners` taken, `owner: field` held).
- 5 LOW (BR-11): the BR-4 phrases count as owner words in the past-act rule, so `the owner approved A; your call on B` is held; the toy pins it.
- 6 LOW (BR-12): BR-4's `for you` is tightened to `(it'?s|up) for you` and `for you to (decide|pick|choose|confirm)`, with `your call`, `you decide`, `yours to` and `item for the owner`; plain prose `this is for you to read` and `the file for you` are taken controls.
- 7 LOW: the goal_steps call is at goal_steps.py:52 and its held path is `if wait:` at line 76 (BR-3).
- 8 LOW (BR-13): done line 4's suite line: the build runs `python3 dev/toy/test-owner-pending-never-auto.py`, `test-dlf-wire.py`, `test-dlf-ledger.py` and `test-one-review-findings.py`, then the package and suite line the other goals end with, and reports its result.

Sixth-read folds (read of head c131b978d, plan blob f40f3ca81: findings 1 to 7; these supersede every earlier line):
- 1 HIGH: the second-person set is: `up to you`, `up for you`, `it's for you`, `you (decide|pick|choose|confirm)`, `your (call|decision|choice|preference)`, `please decide`, `yours to`, `for you to (decide|pick|choose|confirm)` and `item for the owner`, as whole words, case-insensitive. Each is a hold in the toy; `this is for you to read` and `the file for you` stay taken controls. These count as owner words in the past-act rule.
- 2 MED: a `branch_diff` of None is UNPLACED (classify returns "unclassifiable" for diff None, dlf.py:170), so an item whose class cannot be read is held on every path, as done line 2 says and as classify says. This supersedes third-read fold 3. The toy pins: no origin (diff None) held; touches and a readable non-empty diff taken; empty touches with a readable empty diff held. The PR notes name this fail-closed choice.
- 3 MED: the joined-text test first drops every item that is wholly a past owner act (the per-item rule), then runs the plain owner-word match (no exception) on the join of what is left. So a past-act item never makes a plain neighbour held, and never excuses an owner item. The toy pins `the owner approved this earlier` + `pick a name` as taken, and `the owner approved A` + `your call on B` as held.
- 4 LOW (BR-14): `or` and `whether` in the past-act blocklist are whole words; `decid`, `pick`, `choos`, `confirm` are stems. `the owner approved this before` is taken.
- 5 LOW (BR-15): the held path `if wait:` is at goal_steps.py:79; the autoapprove call is at line 52.
- 6 LOW: lines 35, 41, 42 and 62 are rewritten to the folded rules by the build (BR-1, BR-10).
- 7 LOW (BR-16): `unplaced` is false for empty `items`; `ga3` and `gpd` of test-dlf-wire.py stay taken.

## What could break

- A too-wide phrase holds a plain PENDING: the done line 3 toy cases and the existing test-dlf-wire.py cases catch it.
- A one-review goal with empty touches now holds a PENDING it took before: that is done line 2 by design.
- `dlf.py` is changed first by v110-plan-ahead-owner-2: merge main before the edit, and re-read `autoapprove` then.

## Out of scope

`outcomes.py` logic, `classify` and `WORDS`, `guards.pending_items`, the owner's queue format, any wording of existing PENDING lines.

PENDING: none
