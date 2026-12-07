# Template v1.2.0 goal G4-2 (from #6077 "How we build in code", with #6032 where it bears): two owner rules become code that refuses the slip: "search and adopt first" (rule 5), "say how much was read" (rule 4).

- Slug: v120-how-we-build-1-2
- Scope: This goal is the only one that enforces rules 5 and 4; rule 3 is goal v120-touches-commit's; other goals read their results.
- Review: one
- Touches: skills/workflow-delivery/scripts/goal.py, skills/workflow-delivery/scripts/guards.py, skills/workflow-delivery/scripts/reads.py, skills/workflow-delivery/scripts/fit.py, skills/workflow-delivery/references/commands.md, dev/toy/test-review-reads.py, dev/toy/test-how-we-build-1.py, .loop/regression.tsv, skills/workflow-delivery/scripts/flow_steps.py, skills/workflow-delivery/scripts/start_review.py, skills/workflow-monitoring/scripts/watch.py, skills/workflow-delivery/scripts/proctree.py, skills/workflow-monitoring/scripts/proctree.py, skills/workflow-regression/scripts/proctree.py, skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-delivery/scripts/fit_budget.py
- ETA: 313 active minutes (estimate 250m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a goal brief that builds a tool (a new script, command or check) and has no "Searched" line naming at least one online solution and the one adopted, or building our own with a stated reason, when the goal is frozen or its plan is accepted, then the tool refuses with SEARCH_ADOPT_MISSING; a brief with the line passes, and a brief that builds no tool is not asked.
2. Given a reviewer's reply ends with `READ: <40-hex head> full`, when the reply is recorded, then the mark is the reader's `READ-COUNT: <n> of <m>` line; the tool refuses with READ_COUNT_MISMATCH when there is no such line, when n is not equal to m, or when m is not equal to the line count of `git diff <base>..<head>` at the named head (the text the reader is given), and the mark is not kept as full; a line whose two numbers match that count is accepted.
3. The standard package line.

## Verify by hand

1. Run the new toy dev/toy/test-how-we-build-1.py from a clean checkout. Expect: it prints one PASS line per case and exits 0.
2. Freeze a brief that touches a new script with no Searched line (SEARCH_ADOPT_MISSING). Expect: refused, naming the code.
3. Record a reader reply with `READ-COUNT: 120 of 400` (READ_COUNT_MISMATCH). Expect: refused, naming the code.

## Plan record

### Rule 5, search and adopt first

1. Rule: the owner's rule 5, "every goal brief that builds a tool names the online solutions searched and which one it adopts; building our own needs a stated reason."
2. Who keeps it today: nobody by code. It is a written rule; the plan reviewer is asked to look for it and may forget. The goal template (goal.py TEMPLATE) has no field for it.
3. Tool that will enforce it: a `- Searched:` field in the goal template and a check in the freeze/plan-accept path (fit.py, where the frozen fields are read) that refuses SEARCH_ADOPT_MISSING when the goal's touches add a new script (a path under skills/*/scripts or dev/ that does not exist at origin/main) and the field is empty. The check reads the field only; it does not judge the quality of the search.
4. Test showing the slip refused, seen RED first: a case in the new toy dev/toy/test-how-we-build-1.py builds a brief that touches a new script with no Searched line and expects the refusal text; run before the check exists it prints FAIL (no refusal), after it prints PASS. A second case with the line and a third case that builds no tool expect acceptance. The toy exits with success (owner rule 2). The row is added to .loop/regression.tsv.
5. Searched, and adopted: in the repo, existing pieces were found and reused: the goal template and frozen-field reader in fit.py (extended, not replaced), the refusal-code table in references/commands.md (new codes added there), and the REVIEW_* style of refusal in reads.py. Origin branches checked: none carries a Searched field (the loop/adopt* branches are about adopting a repo, not about this rule). Online, to be searched and recorded by the builder before writing code: schema-validation of a pull-request template field (for example the "required checklist item" checks in common PR-template actions) and commit-message / PR-body linters. Expected adoption: reuse our own frozen-field reader; no outside package, because the check is one regex over one field and the template must stay standard-library only (reads.py states this constraint). Building our own is the stated reason.
6. Estimate: 130 minutes.

### Rule 4, say how much was read

1. Rule: the owner's rule 4, "a reviewer's 'read in full' mark states how many diff lines it read and how many the diff has; a mark where the two differ is not accepted."
2. Who keeps it today: reads.py records `READ: <head> full` and accepts the reviewer's own word ("full is the reviewer's own word", the module docstring says so). The only refusals are REVIEW_UNREAD, REVIEW_NOT_FULL, REVIEW_STALE and READ_LINE; none looks at a count. The count is kept by the reader's honesty and the owner's audit.
3. Tool that will enforce it: reads.py. The reply gains a required `READ-COUNT: <n> of <m>` line; `bad_read` computes the real count, the line count of `git diff <base>..<head>` at the named head (the text the reader is given), and refuses READ_COUNT_MISMATCH when the line is missing, when n differs from m, or when m differs from that count. Goals started before the check keep today's behaviour (the reads_from marker already does this for READ_LINE). This part stays inside the "reads" topic only as far as the mark's count; what a step declares or traces it read is left to goal v120-how-we-build-2.
4. Test showing the slip refused, seen RED first: new cases in dev/toy/test-review-reads.py (the existing toy for reads): a mark with n 120 of m 400, a mark with matching numbers but a wrong real count, and a mark with no numbers each expect READ_COUNT_MISMATCH; a matching mark expects acceptance. Run before the change they print FAIL (accepted), after they print PASS. The toy exits with success. A row for the cases is added to .loop/regression.tsv.
5. Searched, and adopted: in the repo, reads.py and its toy are the piece that fits, extended. Origin branches checked: the gate-hygiene work that built the READ line is already on main. Online, to be searched and recorded by the builder: code-review tools that report lines or files reviewed (for example reviewer-coverage reports in common review bots) and `git diff --numstat` / `--shortstat`. Searched, not adopted: `--numstat` and `--shortstat` count added and removed lines, not the text the reader is given. Adopted: the line count of `git diff <base>..<head>`, the same text the reader reads; no outside review tool, because none attests to what a model reader read, so our own check of the stated numbers is the reason.
6. Estimate: 120 minutes.

### Total estimate

250 minutes of active work (130 + 120) before the margin; 313 with the 25% margin. Tests run on GitHub only.

## PR notes

<!-- Written by the goal's own tool when the goal runs. -->

## PR notes

Merge order: after goal v120-how-we-build-2; this goal brings in main after that goal merges (both edit reads.py and goal_steps.py).

Build notes (the three MUST notes):
1. The RED step on the old code prints a FAIL line, not a TypeError: both toys look the new function up with getattr and print FAIL when it is missing; a crash is not seen-red.
2. The diff count reads bytes: goal_steps.git_bytes runs git without the locale codec or CRLF translation, and reads.diff_lines counts newline bytes.
3. The toys isolate git config: GIT_CONFIG_GLOBAL is the null device and GIT_CONFIG_NOSYSTEM is 1 in the new toy and in test-review-reads.py.
Also built: the diff command is pinned (--no-ext-diff --no-color --no-renames --no-textconv -U3 --submodule=short) and the reader prompt (flow_steps.py) prints it. Not built: accepting the `- Searched (...):` label form (see the gap lines).

Gap lines:
- no Reviewed requirement id yet; source is the approved brief e1/e2
- idea and plan steps recorded after the fact from the accepted plan
- CHECK lines written after the fact from the run folder
- ETA: 313 in the goal text, 265 in the run record (the run record governs; the stop is 265 minutes from the start)
- Departures from the brief: e2 leans to the API figure and e1 to a ready-made checker; this goal counts the pinned git diff and builds one field check, because neither adopted tool attests to what a model reader read (the reason is in the plan)
- The Searched line is checked at goal.py new only: the start_review, watch.py and adopt freeze paths and "plan accept" are not asked, and the three proctree.py TEMPLATE copies are unchanged (the line is written as a literal after the ETA line); a queue entry has no Searched source
- The read count is checked for goals started by goal.py new after this change (checks_from); goals from other constructors are not asked
- bad_read's return type is unchanged: a sibling reads.count_gap carries the new refusal, so the six existing `== ""` toy asserts still hold
- The online search for the Searched line (PR-template and commit-lint checkers, danger-js, review bots) was not run from the build; the plan names it as a candidate list only
- Local run: one local run of dev/toy/test-how-we-build-1.py happened by mistake after it was written (the run-no-local-tests rule); it printed all PASS and counted for nothing; no other local test or lane ran
- Seen-red is not recorded: the rows how-we-build-1-a and -b have an empty seen_red; the RED run on the old code is owed on GitHub
- Not built: the `- Searched (...):` label form, SKILL.md and wiki docs for --searched, the pinned-flag test for diff.renames/context settings
- The toy removes its temp dir with shutil.rmtree(..., ignore_errors=True): on Windows read-only git objects may make it silently leave the temp repo behind
- The toy's git() helper fails a case with `done.returncode and check(False, ...)`: obscure style, but it works
- The toy's cli_ok run leaves the branch loop/toy-searched-tool checked out before the later lines rename main; harmless now, but the later cases do not switch back to main first
