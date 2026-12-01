# owner-pending-never-auto-2 notes

- C867. Order: right after v110-plan-ahead-owner-2, ahead of other PC work except one downstream goal's qa.
- Fixture (generic form of a live case, 2026-11-30): with .loop/config.json "auto_approve": false, `flow.py <goal> review` printed
  `AUTO-APPROVED <goal> review: the owner decides whether X must also appear in Y or whether Z is enough`
- plan text after the record: 3c7f41544, 9b8f38bd8, 7516752e0; read LOW-only; re-record refused (NOT_RUN_BY_FLOW, step already build)

## PR notes (ready for the PR)

- Behaviour change: an item naming the owner, saying you/your, ending in a colon, or holding the whole word below or following is held on every path (deliver-first choices, one_review, auto_approve, plan_ahead, deliver-first off). An item the classifier cannot place (no readable diff, or no touches with an empty diff) is held on every path, and so is a pending result with no text at all. Before, those were taken on some paths.
- Exceptions kept: a purely past one-clause owner act ("the owner approved this earlier"), a --owner flag, a slug ending in a number, and a path token naming an existing file with a slash. A bare file name (owner.py), a bare row name and `none for the owner` are held (the last was already held before this change; it is not a bare none).
- BR-2 / BR-13: role.lane_note (role.py:198-202) can only return "N pass; M not runnable here", so it can never hold an owner or you word; a plain qa or ship pending is taken (the toy pins plain pendings taken).
- BR-3: monitoring/auto.py:74 why_not (the full_auto answerer) has no owner rule and sits outside the Touches: out of scope.
- BR-5: of the last 50 recorded PENDING lines (read from the run replies), the built rule holds 34 on an owner word, 0 on a you, user or human word, 0 on a pointer, 0 on a bare row name; 16 are plain. Unplaceable was not counted (it needs each goal's diff). Not all 34 were taken before: safety-class ones already waited. No text is printed or stored.
- BR-6: done line 3 is read as: nothing held today gets approved; the rule may hold more, never less.
- BR-9: the three existing deliver-first toys (test-dlf-wire, test-dlf-ledger, test-one-review-findings) were run one at a time on this machine and on the base: identical results (all three stop on Windows for a fake-gh or revert-command reason that predates this change), so no case newly holds and none newly fails here; test-dlf-wire stops before its autoapprove checks, so the Mac run is the real check.
- BR-9b: two known fail-open forms outside the Touches: guards.pending_items reads continuation lines only when the PENDING line has no word character, so `PENDING: see below` plus a later owner line yields only the first line (held here by the pointer rule, but the text is never read); underscore forms such as the_owner do not match the whole word.
- BR-14: pointer words as follows, these, listed and see the plan point at text pending_items never reads; known taken forms, not held.
- BR-15 (changed, operation TD): the whole words user and human are held with owner and you; operator, maintainer and someone are still taken.
- BR-18: bare file names (edit owner.py, OWNER.PY) are held, and are named as a kind with the bare row name.
- Done line 5 of the record path: the full goal_steps.record path is covered only through autoapprove with a done result.
- Also held, to be accepted by the owner with done line 3 (BR-6): any item with the whole word you/your, below, following or a trailing colon; a bare pending result with no text, now held with deliver-first off too; an item that cannot be placed under auto_approve or plan_ahead.
- Held beyond done line 3's letter, for the owner to accept at once: owner, you/your forms, user, human, trailing colon, below/following, bare pending, unplaceable. Operator, maintainer and someone are taken (BR-15); a slug such as owner-sign-off-2 is set aside (the decide-word list is pick, choos, confirm, call, approve, decid).
