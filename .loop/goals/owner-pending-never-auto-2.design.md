# Design: owner-pending-never-auto-2

## Problem

A step can end with `PENDING: the owner decides whether X must also appear in Y or whether Z is enough`.
`autoapprove` (dlf.py) sends that text to `choices`, which settles each item through `settle`.
`settle` classifies by safety-class words only, so an owner-question lands in "other" and takes
"the recommended answer"; a one-review goal does the same through `outcomes.settle`.
The step then prints AUTO-APPROVED and the owner never sees the question, even with `auto_approve` false.

## Approaches

1. **One gate at the top of `dlf.autoapprove`.** Before `choices` is called, test each PENDING item:
   if it names the owner as the one who decides, or it cannot be placed, return False (held).
   `goal_steps.record` calls `autoapprove` first for every wait, and a False result falls to its
   existing `state["flow"][step] = "pending"` path, which holds the step and queues the text for the owner.
   Cost: about 15 lines in dlf.py, a few in outcomes.py. Risk: the word match is too wide and holds a plain PENDING.
2. **A new subject in `classify`/`WORDS`** (an eighth safety-like class "owner's call"). Reuses `settle`, but
   `outcomes.settle` and `choices` both walk the safety list, so a new class changes the one-review ledger,
   the start-review items and the hold wording. More files, more risk to done line 3.

## Chosen: approach 1

A pure helper `owner_call(items)` in dlf.py returns the reason an item must wait, or "". It holds:
- an item whose words say the owner decides: a regex over `owner` with a decide-word nearby
  (`owner('s)? (decides|call|choice|decision|to decide|must (decide|choose|say))`, `needs? the owner`,
  `for the owner( to)?`, `up to the owner`, and the reverse order `(decide|call|choice) .{0,20} owner`);
- an item the classifier cannot place: empty after trimming, or `classify` returns "unclassifiable"
  (so it is held, not taken as "other").
`autoapprove` calls it first and returns False on any hit, whatever `auto_approve`, deliver-first or one-review say.
`outcomes.settle` is called only from `dlf.settle`, which `choices` calls after the gate, so one gate covers
all three paths in done line 1. If a direct `settle` caller exists, the plan checks it and adds the same test there.
Everything else is untouched, so a plain "continue" PENDING takes the path it takes today (done line 3).

## What each done line needs

1. A toy (generic text, no downstream names) with deliver-first on and `auto_approve` false: the live-form
   owner-question PENDING must print no AUTO-APPROVED, leave the step pending, and the queue text must name it.
   Same with one_review set, and with `auto_approve` true. Red first on today's code.
2. A toy case: an unplaceable PENDING (whitespace-only item with a result of pending) is held.
3. A toy case: `PENDING: continue with the next file` still takes today's path (AUTO-APPROVED under deliver-first).
4. The package and suite line.

## Open questions

- Which phrases count: the plan fixes the list above and the toy pins each one; a missed phrase fails closed only if unplaceable.
- Order of work: dlf.py is changed first by v110-plan-ahead-owner-2, so the build waits for it and merges main before the edit.

## Update (plan re-read)
The plan replaces the decide-phrase regex above: the built rule is one gate at the top of dlf.autoapprove (owner_call, owner_token, past_act, unplaced), read on every path. The plan and the PR notes in the goal notes are the current text; this design stays as the first approach.
