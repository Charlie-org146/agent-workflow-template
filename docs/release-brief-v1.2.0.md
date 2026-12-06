v1.2.0 brief, approved 2026-12-06 (owner, typed to the console)

## v1.2.0 brief, approved 2026-12-06 (owner, typed to the console)

Written for the release-brief form of RLS-2 (what it is about, what "done" means, the milestone and its due date). It lives with the other briefs in `docs/` (`release-brief-v1.1.0.md` is the neighbour), because the spec (`docs/wiki/spec-RLS.md`) asks only for "a page in the repo". Sources: row 1.2.0 of the version plan (as moved by the owner on 2026-12-06), and the milestone v1.2.0 issues #6073 and #6077 (its title still says 1.6.0; it moved here).

- **What it's about:** v1.2.0 turns rules that people keep by hand today into tools that refuse the slip. "Delivered as written in code" is your first priority; "How we build" moved here from 1.6.0 (#6077), so the way we build is held by code too. Minors and majors go before patches (owner rule).
- **Done when:** (1) a merge with an unlisted gap is refused in a test; (2) each rule in the goals that ship has a tool and a test; any goal moved out is named with its reason; (3) the milestone's tasks are merged, green and settled; (4) it is cut through the minor path (RLS-5).
- **Due date:** fixed time, variable scope. The date is **2026-12-07, end of day Pacific**, set by the owner. If a goal is late, the last goal in the cut order (G5, then G4) moves to the next minor with its reason; the date does not move. A passed date shows as missed with its cause and a new date (RLS-7).
- **Not in it:** the 20 other LATER v1.1.0 findings (#6032) stay open for their own minor; route C's 12 'skips' rows (#6073) go to G1 (a scoping choice you can reverse in review); no new feature outside the ten requirements and four parts of #6073 and #6077.

### The rules it turns into tools

Each rule: who keeps it today, the tool, the test that shows the slip refused, and what was searched. No network was available while drafting, so every "searched" line below is a **candidate list to be checked online by the goal that builds the tool**; the goal's brief must name what it searched and which one it adopts, or state why it builds its own (rule e1).

**(a) The gap at merge, with a fresh reader** (REVW-2, REVW-3, GOAL-8, v110-goal-2-steps)
- Kept today by: the reviewer's habit and the operation session reading each review by hand.
- Tool: the merge step reads the goal's list of steps and the review record on the pull request; a merge with a skipped step, no record, or a reader that was given session context is refused. A safety or privacy gap stops the merge; any other gap becomes a line on the gap list.
- Test: a toy goal that skips one listed step cannot merge; a toy review with no pass/fail record cannot merge; a toy safety gap stops it and a toy other-class gap does not.
- Searched, candidate: GitHub rulesets with required status checks and required reviews; CODEOWNERS; a PR-body check such as danger-js. Leaning: rulesets plus a status check (already the repo's gate), so it adopts, not builds.

**(b) The gap list before the cut** (DCID-3, RED-7, DCID-7)
- Kept today by: the console assembles it by hand at each cut.
- Tool: the cut reads one list built from the spec-change issues and red-team lines, and refuses a cut with an unlisted gap.
- Test: a toy cut with one unlisted gap is refused; the same cut with the gap listed passes; recording a line never stops a goal (DCID-7).
- Searched, candidate: GitHub issue forms and labels, milestone queries with `gh`. Leaning: adopt issue labels and a query; the check itself is a small script.

**(c) The task-end round** (TASK-4)
- Kept today by: the operation session, by hand, at the end of each task.
- Tool: a task closes only when each of its requirements meets its target, and the round lists what each goal left over.
- Test: a toy task with one requirement under target cannot close; with all met it closes.
- Searched, candidate: the sprint-review and blameless-retrospective patterns (adapted); GitHub Projects close rules. Leaning: adapt the pattern, built on the existing task page.

**(d) The goal records** (DCID-1, DCID-2, DCID-8, plus ETAs and writers)
- Kept today by: workers, and the operation session checking them by hand (including which sha a review read and whether an ETA was missed).
- Tool: plan and review records committed on the branch with their step and listed on the pull request; an ETA that passes is marked missed with a cause; one writer per page, refused for a second.
- Test: a toy goal with a step and no record cannot merge; a toy ETA past its time shows missed; a toy second writer to a page is refused.
- Searched, candidate: Architecture Decision Records (MADR); GitHub CODEOWNERS for one writer per page; milestone due dates for ETAs (already adopted by RLS-7). Leaning: adopt MADR's short form. CODEOWNERS alone does not refuse a second writer (any one owner's approval passes, and anyone with write access can push), so the one-writer refusal is a small check of our own.

**(e) How we build** (the five brief rules and the reads parts; each is kept today by being pasted into every brief by hand)
- **e1 Search and adopt first.** Tool: a brief that builds a tool without naming what it searched and adopted, or a stated reason, is refused at the plan gate. Test: a toy brief with neither is refused. Searched: the PR-template checkers (danger-js). Leaning: adopt.
- **e2 Say how much was read.** Tool: a reviewer's "read in full" mark must state lines read and lines in the diff; a mark where the two differ is refused. Test: a toy mark of 40 of 50 is refused; 50 of 50 passes. Searched: GitHub's own diff statistics (`gh pr diff`, the API's additions and deletions). Leaning: adopt the API figure as the count.
- **e3 Commit the touches line.** Tool: every pushed head carries its goal file's Touches line, checked before the push. Test: a toy push whose head lacks the line is refused. Searched: git pre-push hooks and the pre-commit framework. Leaning: adopt pre-commit's pre-push stage.
- **e4 A defect fix needs its test.** Tool: a goal that closes a defect issue must add a test row that names that issue, and the review checks for it. Test: a toy defect goal with no row naming the issue cannot pass review. Searched: "regression test required for bug-fix" checks in danger-js and Codecov patch coverage. Leaning: adopt danger-js style check on the row table.
- **e5 Printed lines need success.** Tool: a test row that checks printed lines also requires exit success. Test: a toy row that matches output but exits non-zero is red. Searched: bats-core's `run` with `assert_success`, and `set -o pipefail`. Leaning: adopt bats-core's pattern in the row runner.
- **e6 Reads (v110-fast-reads-decl, v110-fast-reads-trace).** Tool: each step declares what it reads, and a trace of what it read narrows the declaration, in the same plan gate as e2. Test: a toy step that reads an undeclared file fails the gate; one that declares more than it read is narrowed. Searched: Bazel-style declared inputs; `strace`/`fs_usage` for the trace. Leaning: adopt the declared-inputs idea, build the small trace reader (a stated reason is needed for it: no tool does it for these rows).

### Proposed goal split for the PC (may be adjusted)

| Goal | Covers | Order for the cut |
|---|---|---|
| G1 | (a) gap at merge + (b) gap list before the cut, plus route C's 12 'skips' rows from #6073 (you can reverse this in review) | 1 |
| G2 | (c) the task-end round | 2 |
| G3 | (d) goal records: plan and review records, ETAs marked missed, one writer per page | 3 |
| G4 | (e) part 1: e1 search and adopt, e2 say how much was read, e3 commit the touches line | 4 |
| G5 | (e) part 2: e4, e5, plus e6 reads-decl and reads-trace, reusing `loop/v110-fast-reads-decl` and `-trace` (`-decl` is on origin, as is the older `loop/v110-fast-reads`; `-trace`, `-static` and `-clean` are local only) where they fit | 5 |

G1 to G3 are independent of each other. G4 and G5 touch the plan gate, so they go one after the other, not together. Every goal still names its own Touches line, done lines and "Test row owed" line.

### Revisions

- Approved, 2026-12-06: approved by the owner; done-when (2) now reads that each rule in the goals that ship has a tool and a test, and any goal moved out is named with its reason.
- Draft 1.3, 2026-12-06: the due date is 2026-12-07, end of day Pacific, set by you; fixed time, variable scope (G5, then G4, move out if late).
- Draft 1.2, 2026-12-06: rule (d) now says CODEOWNERS alone does not refuse a second writer, so that refusal is a small check of our own.
- Draft 1.1, 2026-12-06: record numbers removed (issue numbers and plain words instead); the reads branches stated as checked (`-trace`, `-static` and `-clean` are local only); route C's 12 'skips' rows placed in G1, which you can reverse; the due date 2026-12-13 kept, yours to set.
- Draft 1, 2026-12-06: first draft, written for the operation session; awaits your review.
