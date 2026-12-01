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

## The phrase list

A decide-word (`decides?|decision|call|choice|pick|say|choose|approve`) within 25 characters of `owner`, either order, case-insensitive, plus `needs? the owner`
and `up to the owner`. It must not fire on `the owner approved` (past tense) or on `owner` as a path or field name (`owner:`, `owner.py`, `owners`): the toy pins both.

## What could break

- A too-wide phrase holds a plain PENDING: the done line 3 toy cases and the existing test-dlf-wire.py cases catch it.
- A one-review goal with empty touches now holds a PENDING it took before: that is done line 2 by design.
- `dlf.py` is changed first by v110-plan-ahead-owner-2: merge main before the edit, and re-read `autoapprove` then.

## Out of scope

`outcomes.py` logic, `classify` and `WORDS`, `guards.pending_items`, the owner's queue format, any wording of existing PENDING lines.

PENDING: none
