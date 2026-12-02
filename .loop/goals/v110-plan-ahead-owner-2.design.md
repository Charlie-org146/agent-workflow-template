# Design: plan_ahead approves only with the owner's recorded answer

## Problem
dlf.py:325 returns `cfg.get("auto_approve") is True or plan_ahead(...)` when no hold is set. With auto_approve false, plan_ahead alone approves any PENDING at a step, and a live case at step review auto-approved an owner-class PENDING with no owner answer recorded.

## Approaches
1. Delete the plan_ahead term (literal old line 1). Cost: small. Risk: kills the owner's "approve ahead" preflight answer that replan.py:337 still offers.
2. Option b (chosen, owner's words): keep plan_ahead only when the owner's recorded answer exists (fit.plan_ahead true) AND the PENDING classifies outside SAFETY and is classifiable. Otherwise held. Cost: a guard in autoapprove. Risk: classify misreads; mitigated by treating "unclassifiable" as held.

## Per done line
1. Guard in dlf.autoapprove: when auto_approve is not True, plan_ahead counts only with the recorded answer and a classifiable non-SAFETY PENDING.
2. Owner-class (SAFETY/unclassifiable) never approves via plan_ahead, even with auto_approve true; the auto_approve-true path via plan_ahead is also gated.
3. Toy dev/toy/test-plan-ahead-owner.py: fixture is the owner-decision PENDING text of the live case, red on today's code, green after; plus owner-answer-with-safe-PENDING still approves, and owner-class with answer stays held.
4. Only dlf.py, toy, regression.tsv row, notes change; auto_approve-true and held branches untouched.
5. Standard package line.

## Open questions
None for the owner.
