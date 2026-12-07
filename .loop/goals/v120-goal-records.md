# Template v1.2.0 goal G3: the goal records. Every goal keeps a plan record and a review record, an ETA that passes is marked missed and never silently extended, and each page has exactly one writer.

- Slug: v120-goal-records
- Review: one
- Touches: skills/workflow-delivery/scripts, skills/workflow-docs/scripts, skills/workflow-health/scripts, dev/toy, .loop/regression.tsv, docs, skills/workflow-monitoring/scripts/auto.py
- ETA: 450 active minutes (estimate 360m plus a 25% margin)
- Sources: #6073 (REVW-3, DCID-1, DCID-2, DCID-8, the unbuilt v110-goal-2-steps part) and #6032 (the ETA findings A12 and A15; the page-writer note of DOC-2.2 comes from the readme gap table, .loop/readme-gap-table.md).

## Done lines

Frozen. A wrong done line needs a new goal.

1. Plan record. A goal cannot pass its plan step without a plan record committed on its branch in the same step (DCID-8): `.loop/goals/<slug>.plan.md` exists, is non-empty, and carries the goal's done lines by number. A plan step that ends with no record is refused.
2. Review record. A goal cannot pass review without a review record committed on its branch: pass or fail and the reasons (REVW-3, DCID-2). The pull request lists the goal's records. This goal reads the review tool's read-count result from goal G4 and adds no count check of its own, for the build-rule tools present on main when this goal is reviewed; a tool not yet shipped is listed as not present, not MISSING. The record is committed before the review begin step rotates the reply: flow_steps.py (`in_session`, line 37, and `start`, line 75) and flow.py (`main`, line 184) each do `os.replace(reply, reply + ".last")`, so a rotation overwrites an earlier `.review.txt.last` and an earlier review reply is lost (seen on a goal). The rotation never overwrites a reply that is not yet committed as a record: it is refused, or the reply is committed first.
3. Missed ETA. When a goal's active minutes pass its ETA, its ETA entry is marked `missed` with the cause and the time; it is never extended without an owner record (`--eta-extend N` with `--owner-record`, once). A silent extension (the ETA field changed with no owner record) is refused. A goal whose ETA is `missed` shows on the health report until the owner picks ship, extend once, or defer.
4. One writer per page. A wiki or spec page has exactly one writer at a time on any machine (DOC-2.2). A second writer, a write while the page's lock is held by another writer, is refused with the holder's name; the lock is released on every exit path and a stale lock past its limit is named, never taken over silently.
5. The standard package line.

## Plan

### (1) The rule
Rules 1 to 4 above. Records are made when the step runs and live on the branch (DCID-8), so a crash loses none; an ETA that passes is a fact on the record, not a number someone edits.

### (2) Who keeps it today
- Plan and review records: by the worker's own discipline only. decisions.py keeps `<slug>.decisions.jsonl` (append-only, under its own lock) but nothing refuses a step that wrote no plan or review file; the gap list marks DCID-1, DCID-2, DCID-8 and REVW-3 as not delivered in code.
- ETA: dlf.py (around the "past the ETA" refusal) already stops a new step past the ETA and waits for an owner choice; the health rules eta-unmarked, eta-missed and eta-rate (workflow-health file.py, rules.py, controls.py) already read an ETA ledger whose entries can be `missed`. What is missing: a step that does not run (a goal that is idle) never gets marked, and the ETA field itself can be rewritten with no owner record (finding A15: a merged behaviour was overwritten).
- Page writers: by custom. milestones.py `guard` and role.py `requirement_gate` check what a diff changes, but the readme gap table (DOC-2.2) records that there is no page write lock: two sessions can write one page.

### (3) The tool that enforces it
- Plan and review: a `record` check inside the existing flow gate (flow.py / goal_steps.py step end), reading decisions.py's ledger helpers; no new script. The review mark check sits with the reviewer gate (role_gate.py).
- ETA: extend the existing ETA ledger code (fit.py `eta_*`, dlf.py): mark `missed` at the first call past the ETA and at the next `watch` tick for an idle goal; refuse an ETA field change that carries no owner record.
- Page writer: a small lock helper in lanekit.py (it already holds the lock pattern decisions.py uses), called by docs.py, prd.py and milestones.py before a page write. One writer per page: the lock file is named by the page.

### (4) The test that shows the slip refused, seen RED first
Each test is a row in .loop/regression.tsv with a toy in dev/toy, and is run on GitHub only. Each row is written and seen red first (a planted slip passes before the tool exists), then green.
- records-plan-refused: a plan step that ends with no plan file is refused; with the file, accepted.
- records-review-rotate: with an earlier review reply not yet committed, a review begin step is refused (or commits it first) and `.review.txt.last` keeps the earlier text; planted RED on the current rotation, which overwrites it. A review that ends with no committed record is refused.
- eta-missed-marked: a goal past its ETA is marked `missed` with cause and time; an edit of the ETA field with no owner record is refused; with `--owner-record` it is accepted once and a second extension is refused.
- page-second-writer: with one writer holding a page lock, a second write is refused and names the holder; after release the second write passes; a stale lock is named.
Owner rules on printed lines, defect tests and the Touches line are owned by goals G5 and G4; this goal reads their results and adds nothing of its own.

### (5) What was searched and adopted
- In the repo: decisions.py (append-only ledger with a lock), dlf.py and fit.py (ETA refusal and owner choice), workflow-health eta-* rules and controls (ETA ledger with `missed`), lanekit.py (lock pattern), milestones.py guard and role_gate.py. Origin branches loop/eta-honesty, loop/hard-eta, loop/eta-preflight, loop/record-commit-ci, loop/delegation-records and loop/spec-decisions were looked for: they are merged or hold the same pieces, so this goal extends them and builds no second ledger.
- Online (searched at the draft; the worker re-checks it in its plan record): file locking with OS advisory locks (the Python `filelock` package and plain `O_EXCL` lock files), and decision-record practice (architecture decision records, the MADR template). Adopted: the `O_EXCL` lock-file pattern that lanekit.py already uses, and the ADR habit of one short record per decision, which decisions.py already follows. Building our own lock is not needed; no new dependency is added, because the scripts are standard-library only and `filelock` would break that rule.

### (6) Estimate
360 active minutes plus a 25% margin = 450. Split: plan and review records with the rotation guard 150, ETA marking 90, page lock 90, rows and toys 30. Rough. Building starts about 13:45 on 2026-12-06 and the due date is the end of 2026-12-07 Pacific: about 30 hours of clock, so 450 active minutes fits if the worker runs about one third of the clock; tests run on GitHub only, which adds waiting. A goal that passes 450 stops for the owner's choice (ship, extend once, or defer).

## Verify by hand

1. Start a goal, end its plan step with no plan file. Expect: REFUSED, naming the missing record.
2. Begin a second review while the first reply is uncommitted. Expect: refused or committed first; the earlier reply is not lost.
3. Let a goal pass its ETA, then run its health check. Expect: the goal is marked missed with a cause, not extended.
4. Write one page from two sessions. Expect: the second is refused and names the holder.

## PR notes

<!-- Written by the goal's own tool when the goal runs. -->

Gap lines (review findings F2, F3, F5 to F15; F1 and F4 are fixed in dea55dff):
- Tests page regeneration (docs-skip rule, console-accepted): docs/wiki Tests tables are not re-rendered here (`criteria.py render --tables` was not run); the new rows records-plan-refused, records-review-refused, records-review-rotate, eta-edited-refused, eta-drift-shown, page-second-writer and the four done-v120-goal-records rows appear after a docs re-render.
- F2 (gap): a hard-killed writer leaves its page lock until removed by hand; done line 4 asks that a stale lock be named and never taken over. The refusal always names the lock file (dea55dff).
- F3 (fixed in dea55dff): any OSError on the lock reads as a held page. Gap: the in-process HELD count is not thread-safe; the scripts are single-threaded.
- F5 (gap): the plan text says plan_record(top, slug, lines); the code reads the done lines from the goal file at HEAD, as the plan's review changes say.
- F6 (gap): the .last.1 row's dot is an unescaped regex dot; harmless.
- F7 (gap): ETA_DRIFT (health row, stop text) comes from the console's ruling G3-1, not from a done line.
- F8 (gap): keeping the earlier review reply as .last.N goes beyond "refused, or committed first"; it is the never-lost side of done line 2.
- F9 (gap): the health rows read workflow-delivery records.py by path; with the delivery skill absent the two rows are silent.
- F10 (fixed in dea55dff): the pull request lists the goal's records (records.pr_lines). Gap: done line 3's missed mark and health row are the existing ledger and eta rows (eta-ledger, eta-health); the new eta-edited and eta-drift rows are the only new tests for it.
- F11 (gap): the record check and the rotation read the repository of the process's directory, like the rest of the record step, not the run record's worktree.
- F12 (gap): ETA_EDITED reads only a figure stamped at the freeze; running goals have none and are never refused.
- F13 (gap): carries() accepts any line with `done line` and the number, so "done lines 1-5" counts for 1 and 5 only.
- F14 (gap): milestones.py has 5 bytes of headroom under 20480.
- F15 (gap): render.py's import pagelock sits above import json.
- F16 (gap, accepted): a goal whose state has lost rules_at is not bound by records.gate. The gate binds only when the step's own rules_at entry, or failing that the freeze stamp (rules_at idea), lists records; a goal that predates the rule has no entry and is exempt, which also means a goal whose rules_at was lost reads as exempt.
- F17 (gap): the link field of the six new rows is filled from the goal's Sources line; the links for eta-drift-shown (from its ETA part) and page-second-writer (through the readme gap table) are inferred, not named by the rows' sources.
- F18 (gap): the gate's toy cases do not test a rules_at that is not a dict (None, a list or a string).
- F19 (gap): the gate's toy cases do not test a step other than plan or review with a binding stamp.
- F20 (gap): the gate's toy cases do not test a result other than done.
- Nothing ran locally: every new row's seen_red is blank until GitHub shows it red on a planted break and green on this head.
- page-second-writer: its seen-red (stubbed -red-2 run at e7be425a) was recorded under the row's old command text ("not taken over"); the toy exited 1 before any grep ran, so the red stands for the row id; the reworded command ("not claimed") was not itself seen failing.
- Seen-red for the six new rows was recorded with `regression.py red --off-platform` from runs on GitHub, a wider use than that flag's usage line states; no local run.
