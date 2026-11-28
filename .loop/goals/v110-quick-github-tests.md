# Task 1 (D76), QUICK-3 (owner o1171, item 75): no full test lane on the machine. A goal's test or ship step keeps only the rows GitHub cannot run, as a local run; every other row is proven by the pull request's full GitHub run on the exact head. Its own pull request still meets today's gates once.

- Slug: v110-quick-github-tests
- Review: one
- Touches: skills/workflow-delivery/scripts, .loop/config.json, .loop/regression.tsv, dev/toy, docs/wiki, .loop/goals
- ETA: 625 active minutes (estimate 498m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a goal's test or ship step recorded while GitHub is available, then the record gate (role.py need_lane, cover.py need, goal_steps.py's record check) needs no local full lane: it needs a passing local run of exactly the rows GitHub can't run (the .loop/regression-skips.tsv ids the change reaches, or all of them when the change is unmapped), with that run's RESULT line kept in the run record.
2. Given a goal's pull request, then its merge needs a green full GitHub run on the exact head, with no budget and every row named, and refuses on CI_PENDING, CI_RED or CI_MISSING as today.
3. Given GitHub is unavailable (gh fails, or Actions is off for the repo), then the local lane runs as today, and the record names which route was used and why.
4. The size table on main gains a full-test-run form "github" ("the local-only rows pass here and the pull request's full GitHub run passes on the exact head"), and every size uses it. A CHECK line that says "full" when no full local run happened is refused.
5. Each of lines 1 to 4 has a regression row, seen red on a planted break, then green, with a fake gh and no live GitHub call.
6. QUICK-3 and QUICK-5 land on the Quick checks page word for word, as the owner approves them (draft sha256 5b1a719d94348b42204ec72197614983eaa477774868b56fca67fb3e1a5f0d32).
7. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes
- Filed under task 20 (o1175); first frozen under task 1's D76 wording.
