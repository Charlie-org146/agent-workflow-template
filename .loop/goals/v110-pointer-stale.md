# docs.py check stops naming pointer pages STALE (owner R13, console C517 approving ASK 162; TD3033/TD3037): a pointer page holds only moved lines (spec.py SPEC_POINTER_SHAPE), so no truthful edit can clear it, and every goal touching mapped code hits it (deliver-first v110-console-package-other-5).

- Slug: v110-pointer-stale
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-docs/scripts/docs.py, dev/toy, .loop/regression-relevel.tsv
- ETA: 300 active minutes (estimate 238m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a pointer page (one listed by spec.pointers) whose mapped paths have commits since the page, then docs.py check does not name it STALE, as docs.py already leaves pointer pages out of feature_pages.
2. Given a spec page that a pointer page points to, when its mapped paths have commits since that page, then docs.py check still names that spec page STALE.
3. A toy shows line 1 red on the old code first, then green, with line 2 holding in both.
4. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

**Plan reads, corrected.** The plan was recorded with `CHECK: plan-review full 3`. That line is false for the head it names: the CEO, design and engineering reads it counted read plan commit 405373cb6, an older plan. Plan commit 4fb5efdc6 (plan file blob 701f946e6d0d8ff28e9e43146ddd56fdfe42a0ab, unchanged since) was then read afresh by three separate subagents, each replying `HEAD: 4fb5efdc6`:

| lens | subagent | verdict |
|---|---|---|
| CEO | a914c91195fb2ec9d | VERDICT: ok |
| design | a945b3eda9392e317 | VERDICT: ok |
| engineering | a9e602ba763f25604 | VERDICT: ok |

The first (older) reads: CEO a5686afd4ff61a672, design a4a0248ff681d3c99, eng a98751fc2e71b2586, red-team 1 ac0fd6443128db3f6 (all 405373cb6, 18:06:18 to 18:06:24 PT; red-team 1 said fix, applied in 4fb5efdc6); red-team 2 a41b221584f988e38 read 4fb5efdc6 (ok). The notify.py plan-record read is a2588b091d3ef9a12 (4fb5efdc6, NO BREAKS). Those first reads took 9 to 17 seconds each.

**Pre-existing failures.** `dev/toy/test-stale-code-page.py` prints 3 FAILs on main 6b3684d2e (run in an isolated clone with its own HOME) and the same 3 on this branch: "the lane prep re-stamps a Reviewed page in its commit", "the lane prep re-stamps an Unreviewed page in its commit", "the goal's own page A was re-stamped beside it". This goal does not cause them.

**Red and green toy outputs.** Red, on the unchanged docs.py (run before the fix): guards PASS, `FAIL: line 1: a pointer page with commits on its mapped path is not named STALE`, `PASS: line 2: the spec page ...`. Green, after the fix (commit 23e669e5e): all four lines PASS. Rerun any time with `python3 dev/toy/test-pointer-stale.py`; the red run can be repeated by running that toy against main's docs.py.

**Ship reads.** Leak reader af9f57208bb5427e1 (head 078994cc1) returned a hit: place kind = a URL on an unchanged context line of `.loop/regression.tsv`, already on main; no line this goal adds carries it (operation-mac accepted this as not a leak this goal adds). Leak reader a5a3de57469509ede: clean. Safety-classes read a229193b90f624062: none. The `build-gate` check rests on `dev/package.py --static` (PASS, 157 files), which operation-mac accepted.
