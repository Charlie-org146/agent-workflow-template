# Tests on GitHub

- Feature: QUICK-3, QUICK-5
- Release: v1.1.0
- Goals: v110-quick-github-tests
- Needs: 
- Replaced by: 
- Source: task-20-tests-on-github-r1-2026-11-28 (sha256 88988e9413f69cf1aac62bf79d358d81f59d498be3589dd37aec7a2312a1680b), owner o1175; Quick checks page quick-3-feature-draft-2026-11-28 (sha256 5b1a719d94348b42204ec72197614983eaa477774868b56fca67fb3e1a5f0d32), owner o1174

## Purpose

Task 20, Tests on GitHub (owner o1175, item 78, approved as written; its place is after task 2 and the backend work in the owner's order, ahead of tasks 3, 18 and 19): a goal's test or ship step keeps only the rows GitHub cannot run, as a local run; every other row is proven by the pull request's full GitHub run on the exact head. QUICK-3 and QUICK-5 land on the Quick checks page word for word, as the owner approved them (o1174, "ues 76" read as "yes 76"). The goal v110-quick-github-tests was first frozen under task 1's D76 wording (o1171) and is filed here unchanged.

## Done when

- v110-quick-github-tests is merged green, with its done lines 1 to 7 as frozen:
  1. Given a goal's test or ship step recorded while GitHub is available, then the record gate (role.py need_lane, cover.py need, goal_steps.py's record check) needs no local full lane: it needs a passing local run of exactly the rows GitHub can't run (the .loop/regression-skips.tsv ids the change reaches, or all of them when the change is unmapped), with that run's RESULT line kept in the run record.
  2. Given a goal's pull request, then its merge needs a green full GitHub run on the exact head, with no budget and every row named, and refuses on CI_PENDING, CI_RED or CI_MISSING as today.
  3. Given GitHub is unavailable (gh fails, or Actions is off for the repo), then the local lane runs as today, and the record names which route was used and why.
  4. The size table on main gains a full-test-run form "github" ("the local-only rows pass here and the pull request's full GitHub run passes on the exact head"), and every size uses it. A CHECK line that says "full" when no full local run happened is refused.
  5. Each of lines 1 to 4 has a regression row, seen red on a planted break, then green, with a fake gh and no live GitHub call.
  6. QUICK-3 and QUICK-5 land on the Quick checks page word for word, as the owner approves them (draft sha256 5b1a719d94348b42204ec72197614983eaa477774868b56fca67fb3e1a5f0d32).
  7. The standard package line.
