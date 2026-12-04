# Plan: v110-red-lanes-trace-nightly-2 (#6042)

Searched: none needed (fixes our own code; builds no tool).

Cause (by code, red-team reply): the toy's selection() returns cover_claims.PLAN's "pr" list, the diff-based todo, which is empty on main where HEAD equals origin/main; so the pr and nightly cases fail at that one shared check. The job log holds only "FAILED: nightly, pr"; nothing more is needed.

Files: dev/toy/test-lanes-trace-nightly.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Lines: 20
Gates: GitHub's checks at the exact head; one dispatch for the seen-red step; main's first regression.yml push run after merge
Classes: a test change (the toy's selection), a new test row, its levels line, one extra push and one dispatch, each push and dispatch on operation-top's GO

## Safety items (named for the console's rule-7 record)

- Test file edited: dev/toy/test-lanes-trace-nightly.py, selection() only: the PLAN replacement reads planned(LEVEL, None)[0] (the ids of the level's planned rows) instead of planned(LEVEL, None)[1][0]. Every assertion, the 100-row floor and the lanes-trace-check check stay as written; a small selection still fails.
- Row added in .loop/regression.tsv (tab-separated; columns id, level, command, goal, seen_red, description, category, link):
  id lanes-trace-nightly-main-6042
  level land
  command: d=$(mktemp -d) && git clone -q --no-local . "$d/c" && git -C "$d/c" update-ref refs/remotes/origin/main "$(git rev-parse HEAD)" && out=$(cd "$d/c" && python3 dev/toy/test-lanes-trace-nightly.py 2>&1) && printf '%s\n' "$out" | tail -1 | grep -qx "ALL PASS"
  goal: v110-red-lanes-trace-nightly-2:1
  seen_red: written by the tool at step 4 (regression.py red), never by hand
  description: Given a clone of HEAD whose origin/main is HEAD (main's empty diff), when the lanes-trace-nightly toy runs there, then it exits 0 and prints ALL PASS.
  category defect
  link https://github.com/Charlie-org146/agent-workflow-template/issues/6042
  The output is captured first (`out=$(...) &&`), so a toy that fails never reads green (rule 2). The clone has its own .git; no ref in the shared repo moves.
- Level record line in .loop/regression-relevel.tsv (tab-separated, in the form of line 903): lanes-trace-nightly-main-6042<TAB>land<TAB>L1<TAB>none<TAB><TAB><TAB><TAB>default<TAB>. The row-add tool moves it with the row; without it levels_gate.check_read exits 2 on every shard.
- The existing row lanes-trace-nightly and every other row stay as they are.

## Steps (ETA per step, active minutes; history: a dispatch 20 to 24 min, a regression-pr run 24 to 27 min, 52 at most)

1. Commit the goal file's sections and this plan (5m). The Touches line is already in the committed goal file before any push (C2229 rule 3); it already names all three files.
2. Build the red head (25m): add the new row and its levels line only, no toy fix; commit; the console's rule-7 record exists first.
3. Seen-red step (C2296), each push and dispatch on operation-top's GO (60m): (a) one extra push of the red head by one explicit refspec to this goal's own branch; (b) one dispatch of regression.yml on that branch with target set to the row id only (20 to 24 min); (c) `regression.py red lanes-trace-nightly-main-6042 --off-platform --runner linux-ci --commit <red sha>`; the dispatch run must show the new row failed. The PR notes name the extra push and the dispatch run id.
4. Build the fix (20m): selection() change in the toy, as named above; commit.
5. Write "## PR notes" in the goal file and commit it before the fix push (10m): first line Fixes #6042 (https://github.com/Charlie-org146/agent-workflow-template/issues/6042); the red sha, extra push, dispatch run id, the red record line, the fix head's sha; the test and row changes by name; the not-run-here list; the board.py note line.
6. Review (60m): one review pass; the reviewer checks the new row names #6042 (rule 1) and its read mark states lines read and diff lines (rule 4).
7. Route A (60m including the regression-pr run of 24 to 27 min): push the named head by one explicit refspec on operation-top's GO (R20), never --no-verify; open the PR by hand from the goal file's "## PR notes" after the private scan on the exact body text; the PR body says "Fixes #6042" and names these 12 local-only rows "not run here": aut-email-secrets, cut-complete, ls-judge-login, ls-log-bounded, ls-narrow-triggers, ls-nothing-in-repo, ls-plist, ls-private-no-workflow, ls-private-tick, ls-size-budget, ls-usage-steps, package-rows-tracked (read against regression.yml and the PR's checks at the fix head); a board.py note with the PR url and head; qa, ship and pr stay unrecorded in the tool.
8. After merge (30m wait): open main's first regression.yml push run; row lanes-trace-nightly must be green, else #6042 is reopened.

Total ETA: 270 active minutes (goal file says 285).

## Proof

Never locally (C2268). GitHub's checks at the exact fix head pass; the seen-red dispatch shows the new row failed at the red head and it passes at the fix head; main's first push run after merge shows lanes-trace-nightly green. A green PR alone proves nothing about main, since the PR's own table edit makes the old toy pass.

CHECK: plan-review full 3
CHECK: red-team full 2
