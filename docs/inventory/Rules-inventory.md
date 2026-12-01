# Rules inventory: every rule of the console, the printed check-in and operation, with what covers it and what enforces it

Read-only inventory (goal rules-inventory-2). No rule text was changed to make it, and no rule's own words are copied here: each console rule is named by its label with a one-line neutral summary of what it governs.

| Label | Value |
|---|---|
| GREP COMMIT (the commit the greps ran on, before this page was added) | e518b78af5fc |
| BASE (the local ref of main, no fetch) | 95326845edea |
| MERGE-BASE (used by the diff check) | 95326845edea |

## The three sources

1. **Console standing and scheduling rules (ids CH-...)**: the console charter, read only. Standing and scheduling rules by label (S and R), the labels the charter marks retired, folded or removed, and its three lists (what the console decides CH-D, what stays the owner's CH-O, its hard limits CH-L).
2. **Printed check-in rules (ids CI-...)**: the eight rules every check-in prints, read from the console charter as a snapshot. Two of their labels (S1, S2) also exist among the console standing rules; they are told apart by the id prefix: charter S1 is CH-S1, printed S1 is CI-S1.
3. **Operation's standing rules (ids OP-...)**: the operation memory index (a snapshot as of this build session; it is not tracked in the repo) plus the standing rules named in the operation's brief for this goal. A label that two entries share has one id.

## Limits

- Neutral summaries stand in for the rules' words (console ruling): the page carries no owner text, so "words" in the goal's first done line means each rule's label and one-line summary. The console's private records are named by their rule labels only, and "the console's private records" in the goal's third done line means the console's standing rules.
- A covering requirement is graded by reading the spec pages: `(exact)` states the same obligation, `(partial)` part of it; `none` names the page a new requirement would go on; `temporary: retire` is used only for rules the charter itself marks retired, folded, removed or tied to a trial or one task.
- Enforcement is named, not proven: `named check` means I read the check and it asserts the rule; `mentioned only` means a script or row names the rule without asserting it; `none found` means a keyword search of the scripts and the regression command column found no check; `unverified: outside the repo` means the console's own scan and timers, which I do not read.
- The operation list omits rules that are not in the memory index or the brief; TD labels are operation's own rule labels, not console record numbers.

## Counts

| Source | Rows | Table |
|---|---|---|
| Console (CH) | 52 | the first table |
| Printed check-in (CI) | 8 | the second table |
| Operation (OP) | 54 | the third table |

Operation memory index: 59 entries; 5 skipped as facts, not rules; the table has 54 rows: entries that share one rule have one row, and some rows come from the brief alone.

`none found` share: 29 of 54 operation rows, and 0 of 7 console decision rows (CH-D).

Id lists:

- CH: CH-S1, CH-S2, CH-S3, CH-S4, CH-S5, CH-S6, CH-S7, CH-S8, CH-R1, CH-R2, CH-R3, CH-R4, CH-R5, CH-R6, CH-R7, CH-R8, CH-R9, CH-R10, CH-R11, CH-R12, CH-R13, CH-R14, CH-R15, CH-R16, CH-R17, CH-R18, CH-R19, CH-R20, CH-R21, CH-R22, CH-R23, CH-D1, CH-D2, CH-D3, CH-D4, CH-D5, CH-D6, CH-D7, CH-O1, CH-O2, CH-O3, CH-O4, CH-O5, CH-O6, CH-L1, CH-L2, CH-L3, CH-L4, CH-L5, CH-L6, CH-L7, CH-L8
- CI: CI-S1, CI-S2, CI-P1, CI-P2, CI-P3, CI-T1, CI-T2, CI-A1
- OP: OP-TD1763, OP-TD3467, OP-TD2204, OP-TD2213, OP-M31, OP-M27, OP-NOMERGE, OP-M28, OP-M29, OP-TD1229, OP-TD2305, OP-TD2153, OP-M19, OP-M3, OP-TD2938, OP-M30, OP-TD2555, OP-M9, OP-M14, OP-M26, OP-TD2253, OP-M25, OP-TD2822, OP-M32, OP-TD2032, OP-M21, OP-TD3050, OP-M15, OP-TD2568, OP-TD2332, OP-M20, OP-M22, OP-M23, OP-TD2238, OP-TD2239, OP-M17, OP-M18, OP-TD1965, OP-M24, OP-TD2295, OP-TD2596, OP-M13, OP-M12, OP-M16, OP-M2, OP-M5, OP-TD2652, OP-M4, OP-M11, OP-M1, OP-M6, OP-M7, OP-M8, OP-M10

## Console standing and scheduling rules (CH)

| Id | Rule (label and neutral summary) | Covering requirement | Enforcement | Status |
|---|---|---|---|---|
| CH-S1 | Priority of the first task | temporary: retire (folded into CH-R2) | unverified: outside the repo | folded |
| CH-S2 | Scope of work while one task runs | temporary: retire (bound to the first task); partial cover spec-FIRST: FIRST-1 (partial) | unverified: outside the repo | standing |
| CH-S3 | Setup of goals on the second machine | temporary: retire (retired by the charter) | unverified: outside the repo | retired |
| CH-S4 | Resuming a paused goal | temporary: retire (retired by the charter) | unverified: outside the repo | retired |
| CH-S5 | Restart of a stopped goal | temporary: retire (folded into CH-S2) | unverified: outside the repo | folded |
| CH-S6 | Order of owner-task goals against fixes | spec-FIRST: FIRST-1 (exact) | named check: row task-first | standing |
| CH-S7 | Priority of the second task | temporary: retire (folded into CH-R2) | unverified: outside the repo | folded |
| CH-S8 | Memory start-line change | temporary: retire (removed by the charter); the requirement keeps the figures: spec-MACH: MACH-5 (partial) | named check: row mem-start-line-held | removed |
| CH-R1 | Speed and token use | spec-BDGT: BDGT-1 (partial) | unverified: outside the repo | standing |
| CH-R2 | Priority tasks and their consolidation | spec-FIRST: FIRST-1 (partial) | unverified: outside the repo | standing |
| CH-R3 | A one-off progress question | temporary: retire (retired by the charter) | unverified: outside the repo | retired |
| CH-R4 | Keeping workers busy | spec-MACH: MACH-6 (partial) | mentioned only: row mem-start-line-held (does not assert the whole rule) | standing |
| CH-R5 | Use of the second machine | spec-MACH: MACH-2 (partial) | unverified: outside the repo | standing |
| CH-R6 | Work taken when priority goals wait | spec-MACH: MACH-6 (partial) | unverified: outside the repo | standing |
| CH-R7 | Priority of the service backend task | none: a new requirement would go on spec-FIRST | unverified: outside the repo | standing |
| CH-R8 | Case writing and case priority | none: a new requirement would go on spec-FIRST | unverified: outside the repo | standing |
| CH-R9 | Model for helper sessions | none: a new requirement would go on spec-MEANS | unverified: outside the repo | standing |
| CH-R10 | Model for worker sessions | spec-MEANS: MEANS-2 (partial) | unverified: outside the repo | standing |
| CH-R11 | Parallel work | spec-MACH: MACH-6 (partial) | mentioned only: row mem-start-line-held (does not assert the whole rule) | standing |
| CH-R12 | Starting more worker sessions | spec-MACH: MACH-5 (partial) | mentioned only: row mem-start-line-held (does not assert the whole rule) | standing |
| CH-R13 | Small unblocking fixes | spec-FIRST: FIRST-2 (partial) | unverified: outside the repo | standing |
| CH-R14 | Context handling for governing sessions | spec-BDGT: BDGT-6 (exact) | unverified: outside the repo | standing |
| CH-R15 | Gaps between a goal and its feature | spec-DLVR: DLVR-2 (partial) | unverified: outside the repo | standing |
| CH-R16 | Splitting a broken goal | none: a new requirement would go on spec-GOAL | unverified: outside the repo | standing |
| CH-R17 | Fix goals needing manual steps | spec-FIRST: FIRST-2 (partial) | unverified: outside the repo | standing |
| CH-R18 | Stricter safety settings | spec-SAFE: SAFE-3 (partial) | unverified: outside the repo | standing |
| CH-R19 | Merge word for green pull requests | spec-SAFE: SAFE-2 (partial) | unverified: outside the repo | standing |
| CH-R20 | Pushes that bring in main | none: a new requirement would go on spec-QUEUE | unverified: outside the repo | standing |
| CH-R21 | Reassigning idle workers | spec-OPER: OPER-4 (partial) | mentioned only: row session-assign | standing |
| CH-R22 | Overnight mode | none: a new requirement would go on spec-SAFE | named check: rows r22-judge and r22-checkin | standing |
| CH-R23 | Qa lane on the second machine | spec-MACH: MACH-5 (partial) | unverified: outside the repo | standing |
| CH-D1 | Goals the owner did not name | none: a new requirement would go on spec-GOAL | unverified: outside the repo | standing |
| CH-D2 | Fix goals with a workaround | spec-FIRST: FIRST-2 (exact) | named check: row task-first | standing |
| CH-D3 | Reading a priority line | none: a new requirement would go on spec-FIRST | unverified: outside the repo | standing |
| CH-D4 | Reversible design choices | spec-DCID: DCID-1 (partial) | unverified: outside the repo | standing |
| CH-D5 | Questions about tools and settings | spec-ASK: ASK-5 (exact) | unverified: outside the repo | standing |
| CH-D6 | Scheduling rules | spec-FIRST: FIRST-5 (partial) | unverified: outside the repo | standing |
| CH-D7 | Test and regression row changes | spec-TEST: TEST-3 (partial) | mentioned only: row dlf-only-safety-waits (does not assert the whole rule) | standing |
| CH-O1 | Safety classes | spec-SAFE: SAFE-1 (partial) | named check: skills/workflow-delivery/scripts/safety_scan.py | standing |
| CH-O2 | Requirement and feature text | spec-FEAT: FEAT-4 (partial) | mentioned only: skills/workflow-docs/scripts/audit.py (does not assert the whole rule) | standing |
| CH-O3 | Tasks and done lines | spec-TASK: TASK-1 (partial) | unverified: outside the repo | standing |
| CH-O4 | Release cut | spec-RLS: RLS-2 (partial) | unverified: outside the repo | standing |
| CH-O5 | The console's own rules page | none: a new requirement would go on spec-OPER | unverified: outside the repo | standing |
| CH-O6 | Owner-typed approvals | spec-OPER: OPER-2 (partial) | named check: skills/workflow-delivery/scripts/start_answer.py | standing |
| CH-L1 | Private and secret files | spec-SCAN: SCAN-3 (partial) | unverified: outside the repo | standing |
| CH-L2 | Private words and paths in published text | spec-SCAN: SCAN-1 (partial) | named check: skills/workflow-delivery/scripts/private.py | standing |
| CH-L3 | Naming of the service repo | none: a new requirement would go on spec-FEAT | unverified: outside the repo | standing |
| CH-L4 | Where the console writes | none: a new requirement would go on spec-OPER | unverified: outside the repo | standing |
| CH-L5 | Actions the console never takes | spec-ACCS: ACCS-4 (partial) | mentioned only: skills/workflow-monitoring/scripts/govern_hook.py (does not assert the whole rule) | standing |
| CH-L6 | Clock source | spec-FIND: FIND-5 (partial) | unverified: outside the repo | standing |
| CH-L7 | Data versus instructions | spec-OPER: OPER-2 (partial) | unverified: outside the repo | standing |
| CH-L8 | Console token use | spec-BDGT: BDGT-1 (partial) | unverified: outside the repo | standing |

## Printed check-in rules (CI)

| Id | Rule (label and neutral summary) | Covering requirement | Enforcement | Status |
|---|---|---|---|---|
| CI-S1 | Priority of the first task | temporary: retire (bound to CH-S2); partial cover spec-FIRST: FIRST-1 (partial) | unverified: outside the repo | standing |
| CI-S2 | Ready goals getting a worker | spec-MACH: MACH-6 (partial) | unverified: outside the repo | standing |
| CI-P1 | Silent goals | spec-OPER: OPER-7 (partial) | unverified: outside the repo | standing |
| CI-P2 | Late steps | spec-CLOCK: CLOCK-3 (partial) | unverified: outside the repo | standing |
| CI-P3 | Merge after green | spec-QUEUE: QUEUE-4 (exact) | unverified: outside the repo | standing |
| CI-T1 | Weekly usage limit | spec-BDGT: BDGT-7 (partial) | unverified: outside the repo | standing |
| CI-T2 | Timers with nothing to report | spec-BDGT: BDGT-4 (partial) | unverified: outside the repo | standing |
| CI-A1 | Kinds of check-in moment | spec-ASK: ASK-1 (partial) | unverified: outside the repo | standing |

## Operation's standing rules (OP)

| Id | Rule (label and neutral summary) | Covering requirement | Enforcement | Status |
|---|---|---|---|---|
| OP-TD1763 | History rewriting on goal branches | spec-GUARD: GUARD-1 (partial) | none found | standing |
| OP-TD3467 | Hand-written run and record files | spec-DCID: DCID-8 (partial) | none found | standing |
| OP-TD2204 | The keep flag | none: a new requirement would go on spec-GOAL | none found | standing |
| OP-TD2213 | Goal naming | none: a new requirement would go on spec-GOAL | mentioned only: skills/workflow-delivery/scripts/private.py (does not assert the whole rule) | standing |
| OP-M31 | Naming approved files | spec-SCAN: SCAN-1 (partial) | mentioned only: skills/workflow-delivery/scripts/private.py | standing |
| OP-M27 | Reader temporary copies | none: a new requirement would go on spec-REVW | none found | standing |
| OP-NOMERGE | Merging | spec-SAFE: SAFE-1 (partial) | mentioned only: skills/workflow-delivery/scripts/safety_scan.py (does not assert the whole rule) | standing |
| OP-M28 | Queueing pull requests | none: a new requirement would go on spec-QUEUE | mentioned only: skills/workflow-release/scripts/merge.py (does not assert the whole rule) | standing |
| OP-M29 | Checking merge queue entries | none: a new requirement would go on spec-QUEUE | none found | standing |
| OP-TD1229 | Merge preparation lists | none: a new requirement would go on spec-QUEUE | none found | standing |
| OP-TD2305 | Pull request body source | spec-GOAL: GOAL-1 (partial) | mentioned only: row scripts-no-hang (does not assert the whole rule) | standing |
| OP-TD2153 | Pushing and posting | spec-GUARD: GUARD-3 (partial) | mentioned only: .github/workflows/quick-checks.yml (does not assert the whole rule) | standing |
| OP-M19 | Outward actions | spec-ACCS: ACCS-5 (partial) | none found | standing |
| OP-M3 | Worker reports with auto merge | none: a new requirement would go on spec-GOAL | none found | standing |
| OP-TD2938 | Deleting | spec-SAFE: SAFE-1 (partial) | named check: skills/workflow-delivery/scripts/safety_scan.py (the delete class) | standing |
| OP-M30 | Auto-approved safety classes | spec-SAFE: SAFE-2 (exact) | mentioned only: skills/workflow-delivery/scripts/dlf.py | standing |
| OP-TD2555 | Reading pending decisions | spec-SAFE: SAFE-2 (partial) | mentioned only: rows pending-waits and pending-none-goes-on (does not assert the whole rule) | standing |
| OP-M9 | Wording approval | spec-FEAT: FEAT-4 (partial) | none found | standing |
| OP-M14 | Owner-typed words | spec-OPER: OPER-2 (exact) | named check: skills/workflow-delivery/scripts/start_answer.py | standing |
| OP-M26 | Console nudges | spec-OPER: OPER-2 (exact) | none found | standing |
| OP-TD2253 | Reporting private matches | spec-SCAN: SCAN-4 (partial) | named check: row del9-pr-refuses | standing |
| OP-M25 | Private hook files | spec-SCAN: SCAN-4 (partial) | none found | standing |
| OP-TD2822 | The flow settings file | spec-SCAN: SCAN-3 (partial) | none found | standing |
| OP-M32 | Naming the service | none: a new requirement would go on spec-FEAT | none found | standing |
| OP-TD2032 | Network access for readers | spec-REVW: REVW-2 (partial) | none found | standing |
| OP-M21 | Leak-check passes | spec-SCAN: SCAN-1 (partial) | mentioned only: skills/workflow-delivery/scripts/private.py (does not assert the whole rule) | standing |
| OP-TD3050 | Counted reads and plan edits | spec-REVW: REVW-2 (partial) | mentioned only: skills/workflow-delivery/scripts/reads.py (does not assert the whole rule) | standing |
| OP-M15 | Plan record checks | spec-REVW: REVW-2 (partial) | mentioned only: skills/workflow-delivery/scripts/reads.py | standing |
| OP-TD2568 | In-session reply handling | none: a new requirement would go on spec-REVW | none found | standing |
| OP-TD2332 | Acknowledging worker commits | none: a new requirement would go on spec-REVW | none found | standing |
| OP-M20 | Idle worker events | none: a new requirement would go on spec-OPER | none found | standing |
| OP-M22 | Stop questions | none: a new requirement would go on spec-OPER | none found | standing |
| OP-M23 | Reporting a pass | spec-PRTS: PRTS-3 (partial) | none found | standing |
| OP-TD2238 | Live regression runs | spec-ACCS: ACCS-5 (partial) | none found | standing |
| OP-TD2239 | Reds under the memory floor | spec-TEST: TEST-3 (partial) | mentioned only: skills/workflow-regression/scripts/lanes_cli.py (does not assert the whole rule) | standing |
| OP-M17 | Heavy-job starts | spec-MACH: MACH-5 (partial) | named check: row mem-start-line-held | standing |
| OP-M18 | Stopping processes | none: a new requirement would go on spec-MACH | none found | standing |
| OP-TD1965 | Where toys run | none: a new requirement would go on spec-TEST | none found | standing |
| OP-M24 | Bulk fetch limits | spec-OPER: OPER-6 (partial) | mentioned only: skills/workflow-regression/scripts/actions.py (does not assert the whole rule) | standing |
| OP-TD2295 | Resuming stopped goals | spec-ACCS: ACCS-3 (exact) | mentioned only: row guards-resume | standing |
| OP-TD2596 | Freezing goals on the second machine | spec-MACH: MACH-2 (partial) | none found | standing |
| OP-M13 | Archiving workers | spec-OPER: OPER-4 (partial) | mentioned only: row hands-off-archive (does not assert the whole rule) | standing |
| OP-M12 | Session chores and sending caps | spec-OPER: OPER-6 (exact) | mentioned only: skills/workflow-monitoring/scripts/unattended.py (does not assert the whole rule) | standing |
| OP-M16 | Worker model and effort | spec-MEANS: MEANS-2 (partial) | none found | standing |
| OP-M2 | Where agent steps run | spec-OPER: OPER-1 (partial) | named check: row app-refuses-headless-4184 | standing |
| OP-M5 | Routine tasks | spec-OPER: OPER-6 (partial) | none found | standing |
| OP-TD2652 | Report batching | none: a new requirement would go on spec-OPER | none found | standing |
| OP-M4 | Asking the owner | spec-OPER: OPER-3 (exact) | named check: row mon11-full-auto | standing |
| OP-M11 | Times and claims | spec-FIND: FIND-3 (partial) | none found | standing |
| OP-M1 | Check-in layout | spec-BOARD: BOARD-3 (partial) | mentioned only: row reply-hook-blocks (does not assert the whole rule) | standing |
| OP-M6 | Demo promotion | none: a new requirement would go on spec-RLS | none found | standing |
| OP-M7 | Board layout | spec-BOARD: BOARD-2 (partial) | mentioned only: rows board-views-cards and board-views-lines (does not assert the whole rule) | standing |
| OP-M8 | Board template | spec-BOARD: BOARD-1 (partial) | mentioned only: rows board-views-cards and board-views-lines | standing |
| OP-M10 | Tool adoption | spec-FEAT: FEAT-5 (partial) | none found | standing |

## Skipped memory-index entries (facts, not rules)

| Entry | Reason |
|---|---|
| skipped-1 | a fact: public profile and link addresses |
| skipped-2 | a fact: which accounts and sessions are current |
| skipped-3 | a fact: which session is current |
| skipped-4 | a fact about one watcher's name flips |
| skipped-5 | a fact about the current state of one setting |

## Shared labels

Entries that share one rule have one row: OP-TD2032 covers two entries, OP-M27 covers two, OP-TD2253 and OP-TD2938 each also cover a brief rule of the same meaning. The first summary is kept.

