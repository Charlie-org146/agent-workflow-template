# Plan: v120-touches-pr-check

Files: skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-delivery/references/commands.md, dev/toy/test-touches-pr-check.py, .loop/regression.tsv
Lines: 190
Gates: TOUCHES_UNCOMMITTED
Classes: a change to what a feature promises

There is no design file for this goal; the basis below comes from the freeze pack.

## Scope

- Scope: This goal is the only one that enforces rule 3; other goals read its result. It takes the place of v120-touches-commit, which is parked unbuilt and unpushed at 4c4263e9. `goal.py touches` keeps today's behaviour and makes no commit. Only the push that `goal.py pr` makes is checked; other pushes of loop/<slug> are named as unchecked in the design's Limits. Its build gates rule 3 with checks_from.

This is not in the goal file because `goal.py new` has no flag for it.

## Basis (from the freeze pack, word for word)

Verify by hand:

1. Run the new toy dev/toy/test-touches-pr-check.py from a clean checkout. Expect: it prints one PASS line per case and exits 0.

Plan record, rule 3, commit the touches line:

1. Rule: the owner's rule 3, "a worker commits the goal file in the same step that adds a Touches line, before its first push, so every pushed head carries its own Touches line."
2. Who keeps it today: `goal.py touches SLUG --add PATH --why T` (guards.cmd_touches, guards.py :429-448 at ab82aff84) records the path in the run's extra file only. `goal.py pr` (goal_steps.py :218-220) rewrites the goal file's Touches line from the recorded touches with guards.sync_touches and commits it as "Goal: <slug> touches" when the file changed. Nothing checks that the head it then pushes carries the line: sync_touches changes nothing when the goal file has no Touches line or cannot be read, and a failed commit is not checked.
3. Tool that will enforce it: in `goal.py pr`, after that commit and before any push, read the goal file at HEAD and refuse TOUCHES_UNCOMMITTED when its Touches line does not carry every recorded path. The refusal is listed in references/commands.md.
4. Test showing the slip refused, seen RED first: cases in dev/toy/test-touches-pr-check.py, each in a temporary repo, never the real one: a goal file with no Touches line, and a recorded path the head's line lacks, each expects TOUCHES_UNCOMMITTED and no push; a head that carries every recorded path is accepted. Before the change the refusal cases print FAIL. The toy exits with success. Row added to .loop/regression.tsv.
5. Searched, and adopted: guards.sync_touches, guards.touches_of and the "Goal: <slug> touches" commit that `goal.py pr` already makes are adopted; the new check reads their result. No new hook and no dependency.
6. Estimate: to be set by the plan.

## Claims checked at HEAD 6466aca1

Paths are under skills/workflow-delivery/scripts/.

- `cmd_touches` is guards.py:429-448. Holds. It is the operation's command (:430), adds the path to the extra file (:435) and, for a small goal, records a new size there too (:444-446). It writes no goal file and makes no commit.
- Recorded touches are `touches_of`, guards.py:193-195: the run state's list plus the extra file's, read from disk at each call.
- `goal.py pr` syncs and commits at goal_steps.py:218-220. Holds, with one difference: the commit runs whenever the goal file is dirty for any reason (:219), not only when `sync_touches` changed it.
- `sync_touches` is guards.py:209-221. Holds: no Touches line means no change (:216-218), and `OSError` returns False (:213-214). Only `OSError` is caught, so a file the machine's locale cannot decode raises instead.
- "A failed commit is not checked": does not hold. `git()` runs with check=True, and a failed call refuses through no() (goal.py :55-63), so today a failed commit at goal_steps.py:220 stops `goal.py pr` before any push.
- "Nothing checks that the head it then pushes carries the line": holds for goal_steps.py:190-275, where no line reads the Touches line back. The push is made inside `_s.fit.pr_open` (:262), which was not re-read for this plan. The helpers called between :207 and :262 were not read either, so that none of them pushes the branch is unverified.
- `guards.touches_of` and the commit's subject are as item 5 says.
- Item 3 says "at HEAD". The done line says the head `goal.py pr` would push, and the push is of the goal's branch, so the check reads `state["branch"]`.
- Item 4 says "The toy exits with success". Read here as: exit 0 when every case passes, nonzero when any case prints FAIL. A toy that exits 0 on the old code may never be seen red.
- Item 6: the goal file already shows an estimate of 201 minutes. This plan's own estimate is 100 active minutes.

## Build steps

1. Toy first: `dev/toy/test-touches-pr-check.py`, each case in a temporary repo with the caller's `GIT_*` dropped and a local bare remote. Cases: (a) a goal file with no Touches line and one recorded path is refused with `TOUCHES_UNCOMMITTED`, naming the goal file and the fix, and nothing is pushed; (b) a recorded path the head's line lacks, made by a pre-commit hook that fails the touches commit, is refused the same way; (c) a head with no goal file is refused the same way; (d) a path recorded while the lane runs is refused before the push; (e) a head that carries every recorded path is accepted; (f) no recorded touches and a line reading "not declared" is accepted; (g) a goal with no `checks_from` behaves as before; (h) `goal.py touches` leaves HEAD unchanged. On the old code (a) to (d) print FAIL without crashing.
   Reads: goal_steps.py `cmd_pr`; guards.py `sync_touches`, `touches_of`, `cmd_touches`; one existing toy that drives `cmd_pr`.
2. Red first: add the toy's row to `.loop/regression.tsv`, commit the toy and the row alone, and push that commit before any code change, only by the route the console words, after its scan and the leak readers. The red run is one dispatch of `regression.yml` on the goal branch with the row id as target, on the console's word. No code step starts before the red run is seen.
   Reads: .loop/regression.tsv.
3. The check, in `goal_steps.py`: one function that reads `.loop/goals/<slug>.md` from the branch with `git_bytes` (:22-25), takes the first `- Touches:` line, splits it on commas, and refuses through `_s.guards.refuse_no_try` with `TOUCHES_UNCOMMITTED` when a path from `touches_of` is not in it. A missing file or line carries nothing. It runs only for goals with `checks_from`. Call it right after the touches commit (after :220, before the goal file is read at :222), and again before :260, ahead of the push at :262. Make the commit at :220 with check=False and, when it fails, refuse at once with TOUCHES_UNCOMMITTED, naming the goal file, the fix and git's error, before any push, so nothing that stops today stops less.
   Reads: goal_steps.py :16-25, :128-131, :190-275; guards.py :193-221; goal.py `run`, `git`, `goal_file`.
4. The refusal row for `TOUCHES_UNCOMMITTED` in `references/commands.md`, saying which push is checked and which goals.
   Reads: references/commands.md, the `pr` and `touches` text.
5. Green: the row passes on GitHub for the changed head; fill its `seen_red` date from the run of step 2.
   Reads: .loop/regression.tsv.
6. Fill the goal file's "Verify by hand" with the pack's step above and commit it. Done lines are not touched.
   Reads: the goal file.

Done line 1 is tested by cases (a) to (h). Done line 2 (package) is steps 1, 2 and 4.

## What could break

- Toys that call `cmd_pr` directly with a goal marked `checks_from` and no matching Touches line would now be refused; which ones do is not checked here.
- A size cap on goal_steps.py, if a test sets one, was not checked here.
- A goal file written in a non-UTF-8 locale with a non-ASCII path in its Touches line would be refused.

## Build notes

1. A goal with no recorded touches, whose line reads "not declared", must pass the check. With nothing recorded there is nothing to carry, so the check passes without looking for the line. The done line's "a missing Touches line or goal file counts as not carried" is read as applying to recorded paths.
2. `goal.py touches` run while `goal.py pr` runs: the check reads the recorded touches afresh each time. A path recorded before the second check is refused, and running `goal.py pr` again writes and commits it. A path recorded after the second check is not seen: a limit.
3. The check reads the goal file from the branch itself and never infers it from the "Goal: <slug> touches" commit or from the working file; a failed touches commit is refused as build step 3 says.

The refusal's fix text prints the exact line the file needs: run `goal.py pr <slug>` again, and if it refuses again, put that line in the goal file, commit it and rerun.

## Limits

- The other pushes of loop/<slug> are not checked by this goal: the finding push, `wiki.py prepare --commit` and the machines handover.
- A hand `git push` is not checked.
- Goals without `checks_from` are not checked.
- A path recorded after the second check and before the push is not seen.

## Out of scope

Any commit by `goal.py touches`, a git hook, and the handling of line endings and encoding in `sync_touches`.
