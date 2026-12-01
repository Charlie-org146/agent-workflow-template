# Plan: v110-plan-ahead-owner-2

Files: skills/workflow-delivery/scripts/dlf.py, dev/toy/test-plan-ahead-owner.py, .loop/regression.tsv, .loop/goals/v110-plan-ahead-owner-2.notes.md

Lines: 140
Gates: none
Classes: none

## Checked against the code
- `dlf.autoapprove` (dlf.py:321) ends `return cfg.get("auto_approve") is True or g.fit.plan_ahead(...) if held is None else held`; `fit_budget.plan_ahead` (line 50) is `step == "plan"` plus the recorded preflight answer "approve ahead". `dlf.classify` (169), `SAFETY` (144) and `settle` (237, treats SAFETY or "unclassifiable" as wait) exist.
- The live case printed AUTO-APPROVED at step `review`, but plan_ahead is true only at `plan`. So the build starts by reproducing it: the toy first runs the live-case PENDING text through `autoapprove` on today's code with auto_approve false and records WHICH term returned True. If it is plan_ahead, the fix below covers it. If it is the deliver-first `choices` path or another caller, that is outside line 4's one path: stop and report as PENDING, change nothing else.

## Build steps
1. Toy `dev/toy/test-plan-ahead-owner.py` (calls `dlf.autoapprove` with a stub `g`, no network): cases (a) live case PENDING text, auto_approve false, owner answer recorded, step plan: old code approves, red on main first; (b) same, no recorded answer: held; (c) owner answer recorded, benign classifiable PENDING: still approves (positive control); (d) SAFETY-class PENDING with the answer and with auto_approve true: plan_ahead never approves; (e) other branches (auto_approve true benign, held from `choices`) unchanged. Seen red on main before the fix.
2. `dlf.py`: add a small helper `ahead_ok(g, state, step, pending, why)`: true only when `g.fit.plan_ahead(...)` and `classify("choice", text, state touches, g.fit.branch_diff(g))` is neither in SAFETY nor "unclassifiable". `autoapprove` uses it in place of the bare plan_ahead term; `auto_approve is True` and the `held` branch stay exactly as they are.
3. Row `plan-ahead-owner` in `.loop/regression.tsv` (level land, toy command, goal v110-plan-ahead-owner-2:1, seen_red date), and notes.
4. Run only this toy alone, plus test-dlf-wire.py alone if memory allows (light); no suite or lane until memory is under control.

## Test per done line
1: toy (a),(b),(c). 2: toy (d). 3: red-first run on main then green. 4: diff check of touched files, toy (e). 5: standard package line, run later by the lane.

## What could break
classify may need `diff` and `paths`; with neither it returns unclassifiable, so plan_ahead holds where it approved before (intended, fails closed). test-eta-preflight.py pins `fit.plan_ahead` itself, which is untouched.

## Out of scope
replan.py's offer and commands.md docs, deliver-first `choices`, any other approval rule.
