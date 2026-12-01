# Plan: owner-pending-never-auto-2

Design: `.loop/goals/owner-pending-never-auto-2.design.md` (one gate at the top of `dlf.autoapprove`; the rule below replaces the design's phrase regex, per operation TD3507).
Files: skills/workflow-delivery/scripts/dlf.py, dev/toy/test-owner-pending-never-auto.py, .loop/regression.tsv
Lines: about 100
Gates: none
Classes: none

## Claims checked against the code (read 1 to 7)

- `dlf.autoapprove(g, state, pending, step, cfg, result, why)` is at dlf.py:321 and is the only path a PENDING takes to approval: goal_steps.py:52 (`auto = wait and dlf.autoapprove(...)`). A False result goes to the held path (`if wait:` at goal_steps.py:79), which queues the text for the owner. A `STEP: done` reply that carries an owner PENDING line is held the same way.
- Today `choices` (deliver-first on) settles each item through `dlf.settle`; a one-review goal goes on to `outcomes.settle`, which never calls `classify`; deliver-first off returns `auto_approve is True or plan_ahead(...)`. `dlf.settle` is called only from `choices` and fit.py:212 (a red-team break, not a PENDING). So one gate at the top of `autoapprove` covers every PENDING path.
- `classify` (dlf.py:169-172) returns "unclassifiable" when `diff is None`, or for a plan/choice stop with no cls, no paths and no diff.
- `fit.branch_diff` returns None when the diff cannot be read and "" for an empty diff.
- `outcomes.py` needs no change; it stays in the Touches only as a superset.

## The rule (replaces every earlier phrase list and fold)

`autoapprove` builds `items = pending + [why] * (result == "pending")` and returns False, on every path, when `owner_call(g, items)`, `safety_named(items)` or `unplaced(g, state, items)`, tried in that order (so the diff is read only when the first two did not hold).

`owner_call(items)`: an item is HELD when, after the exceptions below are taken out of it, it still contains the whole word `owner`, `owner's`, `owners`, `you`, `your`, `yours`, `yourself`, `yourselves`, `user` or `human` (case-insensitive). No phrase list: any mention of the owner, or any address to "you", holds.

Exceptions (taken out of the item first; each is a named toy control):
- (a) a purely past owner act: `owner (approved|said|decided|confirmed|answered|chose)`. The item is excused only when it is ONE clause (no `;`, `,`, `?`, `and`, `but`; a trailing question voids the exception, so `the owner approved this earlier?` is held and `the owner approved this earlier.` is taken) and, with that phrase removed, every word left is in the closed tail `this|the|a|an|earlier|before|already|just|now|plan|change|item|step|choice`. Anything else is held, so `the owner approved A; B still needs sign-off`, `the owner approved the plan; B is awaiting approval`, `the owner approved A and B needs review` are held. So `the owner approved this earlier` is taken; `the owner approved A; your call on B`, `the owner decided: pick A or B` and `the owner decided whether X or Z` are held.
- (b) flag, slug and path tokens: a whitespace-delimited token that is a `--owner...` flag, `owner` hyphen words ending in a number with no decide word in them, excused ONLY when the whole token, or the token without its `owner-` prefix and `-<n>` suffix, is a real goal slug (a file `.loop/goals/<slug>.md` exists under the root, checked like the file paths; `owner-pending-never-auto-2` is excused; `owner-needs-2` and `needs owner-review-3` are held; `owner-decides-2` is held; decide words: `decid|pick|choos|confirm|call|approve`), or a PATH token (TD3514, narrow): a whitespace-delimited token that contains `/` AND names a file that EXISTS in the repo (checked with `os.path.isfile` under `g.root()`; a trailing comma, period or bracket is not stripped, so it is held). Only that token is set aside; the rest of the line is still scanned. A bare file name with no `/` (`owner.py`, `OWNER.PY`, `test-owner-pending-never-auto.py`) is NOT a path token and is held; so is a `/` token naming no file (`owner/operator decides`, `ask owner/you`, `you/owner to pick`) and `owner.decides`. `owner-only call`, `owner-level decision` and `owner-decides X` are NOT such tokens and are held; a bare row name with no number (`owner-pending-never-auto`) is held (fail closed, noted in the PR).

`autoapprove` also holds, on every path: (i) `result == "pending"` with empty `items` (a bare `STEP: pending` with no text; before, deliver-first off with `auto_approve` true approved it); (ii) an item that ends in `:` or holds the whole word `below` or `following` (a pointer to text the line reader may not have captured).

`unplaced(g, state, items)`: false for empty `items`; else true when, for any item, `classify("choice", item, paths=state touches, diff=g.fit.branch_diff(g))` is "unclassifiable". A None diff is unplaced (fail closed), empty touches with an empty diff is unplaced, touches with a readable diff is placed. It applies on every path (done line 2 literal) and reads `one_review` nowhere.

## Build steps

1. Toy first (`dev/toy/test-owner-pending-never-auto.py`, `# windows: ok`, shaped like test-dlf-wire.py: the real `dlf.autoapprove` on a throwaway repo WITH an `origin/main`, touches set, deliver-first on, `auto_approve` false). Every case below is seen red on today's code, except the controls, which pass on both.
2. HOLD cases (each also with `auto_approve` true, one-review set, deliver-first off with `auto_approve` true, and `plan_ahead`): the live form `the owner decides whether X must also appear in Y or whether Z is enough`; `owner's call`; `needs the owner`; `up to the owner`; `the owners decide`; `ask the owner`; `defer to the owner`; `the owner should confirm`; `owner prefers`; `owner to sign off`; `to be decided by the owner`; `the owner, after reading both files, picks`; `Ask the owner: X`; `needs the owner.`; `owner: field`; `owner-only call`; `owner-level decision`; `owner-decides X`; `owner-decides-2`; `edit owner.py`; `test-owner-pending-never-auto.py`; `OWNER.PY`; `edit dev/toy/no-owner-x.md` (a `/` token naming a file that does not exist); `see docs/owner-x.md; owner decides Y` (the file EXISTS in the throwaway repo; only the token is set aside and the rest of the line is held); `decisions below`; `see the following:`; a bare `STEP: pending` with no PENDING line and no why (deliver-first off, `auto_approve` true); `the owner approved A; B still needs sign-off`; `the owner approved the plan; B is awaiting approval`; `the owner approved A and B needs review`; `your call on B`; `the user decides X`; `needs a human call on Y`; `up to you whether X`; `you decide`; `you pick`; `your decision`; `your choice`; `for you to confirm`; `please confirm, you`; `item for the owner`; `yours to`; `decide yourself`; `owner/operator decides`; `ask owner/you`; `you/owner to pick`; `owner.decides`; `none for the owner` and `nothing for the owner here; owner decides X` (exception (c) was dropped by TD3513: both are HELD); the one-item `the owner approved this earlier; pick a name`; the mixed `the owner approved A; the owner wants B first`, `...; owner to sign off on B`, `...; ask the owner about B`, `...; your call on B`; `the owner decided: pick A or B`; `the owner said to wait, then decide whether X`; `the owner decided whether X or Z`; a step with one owner item among plain items; an owner word in `why` beside a plain PENDING line; a `STEP: done` reply with an owner PENDING line through `goal_steps.record`, which leaves it pending for the owner.
3. TAKEN controls (deliver-first on, and on the other paths where they are taken today): `continue with the next file`; `pick a name`; `approve it`; `the owner approved this earlier` alone and as one of TWO separate PENDING lines beside `pick a name` (each line is judged alone); `the owner approved this before`; `edit dev/toy/test-owner-pending-never-auto.py` (an existing file with a `/`; the throwaway repo holds it); `--owner-record`; `owner-pending-never-auto-2`; `PENDING: none` (a bare none is dropped by `guards.pending_items` before `autoapprove`, so it never reaches the rule); empty items (`ga3`, `gpd` of test-dlf-wire.py).
4. Done line 2 cases: empty touches with a readable empty diff, and no origin (diff None), each with one-review set: held on every path; touches with a readable non-empty diff and no owner, you, user or human word: taken.
5. In dlf.py add `owner_call(items)` and `unplaced(g, state, items)` and the first lines of `autoapprove`; the rest of `autoapprove` is unchanged.
6. Regression row `owner-pending-never-auto` (level land, `python3 dev/toy/test-owner-pending-never-auto.py`, goal `OPN-1`), seen red on main and green after (`regression.py red --break`), then the package and suite line, preceded by `test-dlf-wire.py`, `test-dlf-ledger.py` and `test-one-review-findings.py` (done line 4).

## Behaviour change (note in the PR)

- Exception (c), a `none for the owner` form, was proposed after read 7 and DROPPED by operation (TD3513): only (a) a purely past act and (b) flag, slug and file-path tokens remain. `PENDING: none for the owner` is therefore held; the PR notes name this change.
- Done line 2 is literal: an unplaceable PENDING is held on every path, including a None diff and the `auto_approve` and `plan_ahead` paths; before, those were taken.
- The rule holds slightly more than today: any PENDING that mentions the owner, the user or a human, or addresses "you", and a bare row name. This is stricter only, against done line 3's "every other PENDING behaves as today"; operation and the owner console are told.
- BR-9: the build runs every existing deliver-first toy first and the PR notes list any case that now holds.

## Named build rules

- BR-1: the toy repo has an `origin/main` for every taken control.
- BR-2: grep `role.lane_note` for the words owner/you; if its boilerplate says them, the step's `why` fallback goes through the same rule and a toy pins a plain qa/ship pending as taken.
- BR-3: the PR notes name `monitoring/auto.py:74 why_not` (the full_auto answerer) as out of scope: it has no owner rule and sits outside the Touches.
- BR-4: `autoapprove` computes `branch_diff` ONCE per call, and only when `owner_call` did not already hold; a git diff on every PENDING on every path, 60 s timeout noted; a failed read is held, never taken. `choices` runs its own diff afterwards; noted.
- BR-5 (operation, C907): the PR notes count, by kind and count only with no text, how many of the last 50 recorded PENDINGs the built rule would newly hold (kinds: owner word, you/user/human word, unplaceable, bare row name). The count runs with the built code in the build, over the recorded PENDING lines; no PENDING text is printed or stored.
- BR-6 (operation, C907): the PR notes name this reading of done line 3: nothing held today gets approved; the rule may hold more, never less.
- BR-8: `ga4` of test-dlf-wire.py (deliver-first off, touches `.claude/settings.json`, `approve it`) must still be taken: the toy repo's `origin/main` diff is readable.
- BR-9b: the PR notes name two known fail-open forms outside the Touches: `guards.pending_items` reads continuation lines only when the PENDING line has no word character, so `PENDING: see below` plus a later `- owner decides X` yields only the first line (held by the pointer rule (ii) here, but the text itself is never read); and underscore forms such as `the_owner` do not match the whole word.
- BR-12 (LOW 3): the toy has a HOLD case for the bare row name `owner-pending-never-auto` (counted as its own kind by BR-5).
- BR-13 (LOW 4): `role.lane_note` (role.py:198-202) can never hold owner or you; BR-2 is a harmless toy for a plain qa/ship pending taken.
- BR-14 (LOW 5): pointer words `as follows`, `these`, `listed`, `see the plan` point at text `pending_items` never reads; they are named in the PR notes with BR-9b as known taken forms, not held.
- BR-15 (LOW 6, changed by operation): the whole words `user` and `human` are HELD with `owner` and `you` (the toy has `the user decides X` and `needs a human call on Y`); other non-owner deciders (`operator decides`, `maintainer`, `reviewer`, `someone decides`) are taken by design, and the owner's holds line in the PR notes says `not held: operator, maintainer, reviewer, someone` so the owner can add them, since done line 1 names the owner; the PR notes list them with BR-9b and list user and human among the holds beyond done line 3's letter.
- BR-16 (LOW 7): `that` and `it` are dropped from exception (a)'s closed tail, so a truncated `the owner decided that` or `approved it` is held.
- BR-17 (diff read, LOW 1): the toy keeps HOLD cases `none for owner` and `no decisions for the owner` (held by the plain owner-word rule).
- BR-18 (LOW 2): the PR notes' behaviour-change list adds the bare file names (`edit owner.py`, `OWNER.PY`), named as a kind in BR-5, and say `PENDING: none for the owner` was held before this change too (it is not a bare none).
- BR-19 (LOW 3): a path token must not start with `/`, `./` or `../`, has no `..` segment, resolves inside the root, and has no segment equal to `owner` or `you`; the toy has a HOLD case with a real file at `./owner` and one at `owner/you`; on a case-insensitive filesystem the check compares the exact name (`os.path.isfile` plus a `realpath` case match).
- BR-20 (LOW 4): step 1's throwaway repo creates `dev/toy/test-owner-pending-never-auto.py` and `docs/owner-x.md` and leaves `dev/toy/no-owner-x.md` absent; the toy asserts those facts before the cases, so no case is held or taken for the wrong reason.
- BR-21 (LOW 5): the toy calls `guards.pending_items` on `PENDING: none` and asserts it returns no item, pinning that a bare none never reaches the rule.
- BR-22 (operation C947, stricter only): `safety_named(items)` holds an item when `safety_scan.text_classes(item)` (item text only, no paths, the module's own list: the seven `dlf.SAFETY` classes with its extra patterns, including a change to what a feature promises and a test loosened or deleted) names any class; the import is lazy because `safety_scan` imports `dlf`; an exception inside it (the import or `text_classes`) HOLDS, never approves (operation, a1), with a toy case that makes `text_classes` raise on every path, red first (5 FAIL on the unwrapped gate), plus a control that the restored scan takes a plain item. The toy has one HOLD case per class (`delete the repo backup`, `issue a refund for the invoice`, `change the sandbox permission mode`, `publish the personal data`, `enable auto-merge as steward`, `reword the requirement text`, `loosen the assertion in the toy`), red first on today's code, and the plain controls stay taken.
- BR-7: the toy has three named cases for it: a mention-only PENDING (`ask the owner about B`, no decide word) held; a purely past act (`the owner approved this earlier`) passing; an `--owner-record` flag and an `owner-pending-never-auto-2` slug passing; all red first except the passing controls, which pass on both.

## What could break

- A plain PENDING with "you" or a bare row name is held: it costs an owner glance, never a wrong approval; the taken-control list pins the plain forms the repo uses.
- `dlf.py` is changed first by v110-plan-ahead-owner-2: the build merges main and re-reads `autoapprove` before the edit.

## Out of scope

`outcomes.py` logic, `classify` and `WORDS`, `guards.pending_items`, the owner's queue format, `monitoring/auto.py`, existing PENDING wording.

PENDING: none
