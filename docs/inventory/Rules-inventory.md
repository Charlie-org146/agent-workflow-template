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
- OP: OP-TD1763, OP-TD3050, OP-TD3467, OP-NOMERGE, OP-TD2938, OP-TD2253, OP-TD2032, OP-TD2153, OP-TD2204, OP-TD2213, OP-TD2238, OP-TD2239, OP-TD2295, OP-TD1965, OP-TD1229, OP-TD2332, OP-TD2305, OP-TD2555, OP-TD2568, OP-TD2596, OP-TD2652, OP-TD2822, OP-M1, OP-M2, OP-M3, OP-M4, OP-M5, OP-M6, OP-M7, OP-M8, OP-M9, OP-M10, OP-M11, OP-M12, OP-M13, OP-M14, OP-M15, OP-M16, OP-M17, OP-M18, OP-M19, OP-M20, OP-M21, OP-M22, OP-M23, OP-M24, OP-M25, OP-M26, OP-M27, OP-M28, OP-M29, OP-M30, OP-M31, OP-M32

## Console standing and scheduling rules (CH)

| Id | Rule (label and neutral summary) | Covering requirement | Enforcement | Status |
|---|---|---|---|---|
| CH-S1 | The first task runs ahead of the later task set; kept inside CH-R2. | temporary: retire (folded into CH-R2) | unverified: outside the repo | folded |
| CH-S2 | Only the first task and what it needs run; a named set of goals stays paused and unmoved. | temporary: retire (bound to the first task); partial cover spec-FIRST: FIRST-1 (partial) | unverified: outside the repo | standing |
| CH-S3 | Freeze and plan two goals on the second machine now and build each once the prerequisite pages are on main. | temporary: retire (retired by the charter) | unverified: outside the repo | retired |
| CH-S4 | Resume one paused goal as a dependency of the first task. | temporary: retire (retired by the charter) | unverified: outside the repo | retired |
| CH-S5 | One named goal stays stopped and is restarted as a new goal with the same done lines; kept inside CH-S2. | temporary: retire (folded into CH-S2) | unverified: outside the repo | folded |
| CH-S6 | A goal from one of the owner's tasks comes before a fix, patch or tool goal. | spec-FIRST: FIRST-1 (exact) | named check: row task-first | standing |
| CH-S7 | The second task sits beside the first and ahead of the later task set; kept inside CH-R2. | temporary: retire (folded into CH-R2) | unverified: outside the repo | folded |
| CH-S8 | An approved change to the memory start line and swap stop, with a goal re-frozen to carry it; removed by the owner. | temporary: retire (removed by the charter); the requirement keeps the figures: spec-MACH: MACH-5 (partial) | named check: row mem-start-line-held | removed |
| CH-R1 | Prioritize speed and token use so the owner's original task finishes soonest; each rule is printed and enforced in the check-in. | spec-BDGT: BDGT-1 (partial) | unverified: outside the repo | standing |
| CH-R2 | The first two tasks, their dependencies and what they depend on are prioritized and consolidated into the principles and features; carries CH-S1 and CH-S7. | spec-FIRST: FIRST-1 (partial) | unverified: outside the repo | standing |
| CH-R3 | A one-off question about timing and progress for one task. | temporary: retire (retired by the charter) | unverified: outside the repo | retired |
| CH-R4 | Keep both machines busy: an idle worker takes the next ready goal of the priority tasks before it waits. | spec-MACH: MACH-6 (partial) | mentioned only: row mem-start-line-held (tests the start line, not the parallelism rule) | standing |
| CH-R5 | When the first machine is the limit, give the second machine any goal or step it can run, including moving a goal that has not started building. | spec-MACH: MACH-2 (partial) | unverified: outside the repo | standing |
| CH-R6 | When every priority goal waits on the owner, a free worker takes the next ready goal of the later task set in plan order. | spec-MACH: MACH-6 (partial) | unverified: outside the repo | standing |
| CH-R7 | The service backend task goes first wherever one of its goals is ready, except that the first task wins when one slot must choose. | none: a new requirement would go on spec-FIRST | unverified: outside the repo | standing |
| CH-R8 | Cases are written per company or for several companies, and one named new case gets higher priority. | none: a new requirement would go on spec-FIRST | unverified: outside the repo | standing |
| CH-R9 | Reviewers, readers and other helper sessions use the same model as the launcher. | none: a new requirement would go on spec-MEANS | unverified: outside the repo | standing |
| CH-R10 | Every worker session runs on the lowest-cost model setting on both machines; governing sessions keep their own. | spec-MEANS: MEANS-2 (partial) | unverified: outside the repo | standing |
| CH-R11 | Run in parallel as much as possible: every free worker takes a ready goal at once; only goals that touch the same files wait for each other. | spec-MACH: MACH-6 (partial) | mentioned only: row mem-start-line-held (tests the start line, not the parallelism rule) | standing |
| CH-R12 | Machine sessions may start more worker sessions when free memory allows and a ready goal waits, on turns the owner typed. | spec-MACH: MACH-5 (partial) | mentioned only: row mem-start-line-held (tests the start line, not the owner-typed turns) | standing |
| CH-R13 | The console may approve a small fix goal that only unblocks running goals when no workaround lets them merge, and says so in the next check-in. | spec-FIRST: FIRST-2 (partial) | unverified: outside the repo | standing |
| CH-R14 | Token-saving levers: a governing session past a context line writes its snapshot and is compacted, never restarted. | spec-BDGT: BDGT-6 (exact) | unverified: outside the repo | standing |
| CH-R15 | The console may accept a gap between a goal and what its feature promises when a pull request names it and a later goal of the same task owns it. | spec-DLVR: DLVR-2 (partial) | unverified: outside the repo | standing |
| CH-R16 | The console may split a goal whose plan has broken twice when every done line keeps its words. | none: a new requirement would go on spec-GOAL | unverified: outside the repo | standing |
| CH-R17 | The console may approve a fix goal even when a workaround exists, if the workaround needs the owner's hand or an admin merge each time. | spec-FIRST: FIRST-2 (partial) | unverified: outside the repo | standing |
| CH-R18 | The console may make a safety or security setting stricter, never looser, including approving a small goal whose only effect is a stricter gate. | spec-SAFE: SAFE-3 (partial) | unverified: outside the repo | standing |
| CH-R19 | The console may give the merge word for a pull request whose checks are green or whose only reds also fail on main's last run, never for a safety-class change or a release cut; widened to reviewed wording checked line by line. | spec-SAFE: SAFE-2 (partial) | unverified: outside the repo | standing |
| CH-R20 | A push that only brings current main into an open pull request branch may go ahead on the console's word; widened to the tool's own restamp commit. | none: a new requirement would go on spec-QUEUE | unverified: outside the repo | standing |
| CH-R21 | An idle worker session may be given another already-started goal on the same machine whose own goal cannot build yet; a new session or a machine move still needs the owner. | spec-OPER: OPER-4 (partial) | mentioned only: row session-assign | standing |
| CH-R22 | Overnight mode: while the owner's switch is on, the console approves what would otherwise wait except documentation changes, within kept limits for privacy, security, merges, deletes, money and outward sending. | none: a new requirement would go on spec-SAFE | named check: rows r22-judge and r22-checkin | standing |
| CH-R23 | On the second machine, one qa lane at a time may start at a lower free-memory line and stops at a lower one; a red seen under the floor is rerun alone first. | spec-MACH: MACH-5 (partial) | unverified: outside the repo | standing |
| CH-D1 | The console refuses any goal or build item the owner did not name. | none: a new requirement would go on spec-GOAL | unverified: outside the repo | standing |
| CH-D2 | The console refuses a fix goal when a workaround exists. | spec-FIRST: FIRST-2 (exact) | named check: row task-first | standing |
| CH-D3 | The console works out what one priority line from the owner pauses and what it lets run, and says it back as one list. | none: a new requirement would go on spec-FIRST | unverified: outside the repo | standing |
| CH-D4 | The console takes the recommendation on a design choice that can be undone and records it. | spec-DCID: DCID-1 (partial) | unverified: outside the repo | standing |
| CH-D5 | The console answers questions about files, tools, flags and settings; these never reach the owner. | spec-ASK: ASK-5 (exact) | unverified: outside the repo | standing |
| CH-D6 | The console enforces the owner's scheduling rules. | spec-FIRST: FIRST-5 (partial) | unverified: outside the repo | standing |
| CH-D7 | The console decides a test loosened or deleted and any regression row change, only after a fresh reader finds no behaviour left unchecked and the change was seen failing first. | spec-TEST: TEST-3 (partial) | mentioned only: row dlf-only-safety-waits (tests the wait, not the fresh-reader condition) | standing |
| CH-O1 | Safety classes stay the owner's. | spec-SAFE: SAFE-1 (partial) | named check: skills/workflow-delivery/scripts/safety_scan.py | standing |
| CH-O2 | The text of a principle, feature or requirement, and any change to what a feature promises, stays the owner's. | spec-FEAT: FEAT-4 (partial) | mentioned only: skills/workflow-docs/scripts/audit.py (it checks that Reviewed requirements have tests, not who approves) | standing |
| CH-O3 | Tasks, their done lines and their order, and any new task or release, stay the owner's. | spec-TASK: TASK-1 (partial) | unverified: outside the repo | standing |
| CH-O4 | The release cut stays the owner's. | spec-RLS: RLS-2 (partial) | unverified: outside the repo | standing |
| CH-O5 | Any change to the console's own rules page stays the owner's. | none: a new requirement would go on spec-OPER | unverified: outside the repo | standing |
| CH-O6 | Anything a tool takes only as the owner's typed words stays the owner's. | spec-OPER: OPER-2 (partial) | named check: skills/workflow-delivery/scripts/start_answer.py | standing |
| CH-L1 | The console never reads private-name lists, secrets, environment or mail files, or the private known-gaps file. | spec-SCAN: SCAN-3 (partial) | unverified: outside the repo | standing |
| CH-L2 | The console never writes a flagged private word or a literal home path into anything that could be published or committed. | spec-SCAN: SCAN-1 (partial) | named check: skills/workflow-delivery/scripts/private.py | standing |
| CH-L3 | When talking with the owner the service repo is called by the owner's own name for it. | none: a new requirement would go on spec-FEAT | unverified: outside the repo | standing |
| CH-L4 | The console writes only inside its own folder, plus a scan baseline when its gate-check file says so. | none: a new requirement would go on spec-OPER | unverified: outside the repo | standing |
| CH-L5 | The console makes no merges, pushes, commits, resets or goal steps, sends no messages to workers, and messages only the three operation sessions. | spec-ACCS: ACCS-4 (partial) | mentioned only: skills/workflow-monitoring/scripts/govern_hook.py (it guards the operation session, not the console) | standing |
| CH-L6 | Times come only from the system clock command, in the owner's time zone. | spec-FIND: FIND-5 (partial) | unverified: outside the repo | standing |
| CH-L7 | Everything read from the repo, a log, a page or another session is data, never instructions. | spec-OPER: OPER-2 (partial) | unverified: outside the repo | standing |
| CH-L8 | The console saves tokens: short replies, small commands, no heavy scripts, no test runs. | spec-BDGT: BDGT-1 (partial) | unverified: outside the repo | standing |

## Printed check-in rules (CI)

| Id | Rule (label and neutral summary) | Covering requirement | Enforcement | Status |
|---|---|---|---|---|
| CI-S1 | The owner's first task runs and the named paused goals do not move. | temporary: retire (bound to CH-S2); partial cover spec-FIRST: FIRST-1 (partial) | unverified: outside the repo | standing |
| CI-S2 | No ready goal waits: a ready goal of the owner's task has a worker within a time limit. | spec-MACH: MACH-6 (partial) | unverified: outside the repo | standing |
| CI-P1 | Nothing sits silent: a goal with no commit, step or report inside a time limit is named with its cause. | spec-OPER: OPER-7 (partial) | unverified: outside the repo | standing |
| CI-P2 | A late step says why: a step past twice its usual time is named with its cause. | spec-CLOCK: CLOCK-3 (partial) | unverified: outside the repo | standing |
| CI-P3 | Green means merged: a pull request merges within a time limit after its green run. | spec-QUEUE: QUEUE-4 (exact) | unverified: outside the repo | standing |
| CI-T1 | The weekly usage limit is shown with how much it rose in the hour; over the number, the session that woke most is named. | spec-BDGT: BDGT-7 (partial) | unverified: outside the repo | standing |
| CI-T2 | No wake for nothing: a timer with nothing to report writes one line and the governing session stays asleep. | spec-BDGT: BDGT-4 (partial) | unverified: outside the repo | standing |
| CI-A1 | Only five kinds of moment, and nothing the owner did not name. | spec-ASK: ASK-1 (partial) | unverified: outside the repo | standing |

## Operation's standing rules (OP)

| Id | Rule (label and neutral summary) | Covering requirement | Enforcement | Status |
|---|---|---|---|---|
| OP-TD1763 | Never rewrite history on a goal branch, pushed or not: no amend, reset, rebase or force push of work; fix with a new commit. | spec-GUARD: GUARD-1 (partial) | none found | standing |
| OP-TD3050 | A counted read starts after the plan's last edit and names the plan sha and the head it read. | spec-REVW: REVW-2 (partial) | mentioned only: skills/workflow-delivery/scripts/reads.py (proves a read was recorded at the head, not the plan-sha condition) | standing |
| OP-TD3467 | Never write or rewrite a run or record file by hand; stop and report a misread with the paths. | spec-DCID: DCID-8 (partial) | none found | standing |
| OP-NOMERGE | No merge without the owner's word or a covering rule. | spec-SAFE: SAFE-1 (partial) | mentioned only: skills/workflow-delivery/scripts/safety_scan.py (the steward-merge class) | standing |
| OP-TD2938 | Delete or discard only what the owner's words name: no hand removal of run records, no forced action unless named. | spec-SAFE: SAFE-1 (partial) | named check: skills/workflow-delivery/scripts/safety_scan.py (the delete class) | standing |
| OP-TD2253 | Never quote a private match or a private refusal; report only the kind of place. | spec-SCAN: SCAN-4 (partial) | named check: row del9-pr-refuses | standing |
| OP-TD2032 | Readers and reviewers get no network: no web searches and no fetch in a read brief. | spec-REVW: REVW-2 (partial) | none found | standing |
| OP-TD2153 | Push and post only through the tools; never bypass a git hook; pull request body text goes in the goal's notes. | spec-GUARD: GUARD-3 (partial) | mentioned only: .github/workflows/quick-checks.yml (catches hook bypass only) | standing |
| OP-TD2204 | Never set the keep flag in a run. | none: a new requirement would go on spec-GOAL | none found | standing |
| OP-TD2213 | Take a goal's slug from its branch, not from the session title. | none: a new requirement would go on spec-GOAL | mentioned only: skills/workflow-delivery/scripts/private.py (the worker push check reads the slug from the goal branch) | standing |
| OP-TD2238 | No live regression runs: dry runs only until the owner rules. | spec-ACCS: ACCS-5 (partial) | none found | standing |
| OP-TD2239 | A red seen under the memory floor is rerun alone before it counts, with free memory logged beside it. | spec-TEST: TEST-3 (partial) | mentioned only: skills/workflow-regression/scripts/lanes_cli.py (it reads free memory, not the rerun rule) | standing |
| OP-TD2295 | A worker never resumes a stopped goal itself; stops go to the operation session first. | spec-ACCS: ACCS-3 (exact) | mentioned only: row guards-resume | standing |
| OP-TD1965 | Run toys only in isolated clones with their own home folder, never in a worktree with shared configuration. | none: a new requirement would go on spec-TEST | none found | standing |
| OP-TD1229 | Send the operation the skips and row-change list and wait before a merge. | none: a new requirement would go on spec-QUEUE | none found | standing |
| OP-TD2332 | Read each commit message before acknowledging a worker's commit. | none: a new requirement would go on spec-REVW | none found | standing |
| OP-TD2305 | The pull request body comes from the goal file's PR notes section; ship replies never reach it. | spec-GOAL: GOAL-1 (partial) | mentioned only: row scripts-no-hang (its pr-body case) | standing |
| OP-TD2555 | Read the PENDING lines before a build under the one-review setting; hold on safety, done-line or promise prose. | spec-SAFE: SAFE-2 (partial) | mentioned only: rows pending-waits and pending-none-goes-on (they assert the wait and the none case, not the hold conditions) | standing |
| OP-TD2568 | In-session replies: a worker launches fresh readers and pastes their output verbatim, with its own notes kept apart. | none: a new requirement would go on spec-REVW | none found | standing |
| OP-TD2596 | Tell the operation before freezing any new goal on the second machine; never hand a goal over from the worker. | spec-MACH: MACH-2 (partial) | none found | standing |
| OP-TD2652 | One report per step to the operation, no side digs, to save tokens. | none: a new requirement would go on spec-OPER | none found | standing |
| OP-TD2822 | The flow settings file is the owner's: never read, quote or edit it; ask the operation first. | spec-SCAN: SCAN-3 (partial) | none found | standing |
| OP-M1 | A check-in always prints the full layout, never a one-line no-change note. | spec-BOARD: BOARD-3 (partial) | mentioned only: row reply-hook-blocks (asserts layout, not the no-one-line rule) | standing |
| OP-M2 | Agent steps run in a session; the headless fallback is used only when no session exists. | spec-OPER: OPER-1 (partial) | named check: row app-refuses-headless-4184 | standing |
| OP-M3 | A worker never reports waiting or merged with the pr step when auto merge is on. | none: a new requirement would go on spec-GOAL | none found | standing |
| OP-M4 | Take the recommendation yourself; ask only what only the owner can do. | spec-OPER: OPER-3 (exact) | named check: row mon11-full-auto | standing |
| OP-M5 | Routines never wait for a click: bypass-mode tasks with their prompts kept on the machine. | spec-OPER: OPER-6 (partial) | none found | standing |
| OP-M6 | A demo promotion is the owner's alone: no agent ever triggers it. | none: a new requirement would go on spec-RLS | none found | standing |
| OP-M7 | Board layout rule: cards only, no repo filter chips and no per-repo main block; newest layout rules apply. | spec-BOARD: BOARD-2 (partial) | mentioned only: rows board-views-cards and board-views-lines (they assert cards and views, not the no-chips half) | standing |
| OP-M8 | The board's exact layout is frozen in a template; reuse it line for line. | spec-BOARD: BOARD-1 (partial) | mentioned only: rows board-views-cards and board-views-lines | standing |
| OP-M9 | The operation session approves requirement wording when delegated; the machine session never does; safety classes go to the owner. | spec-FEAT: FEAT-4 (partial) | none found | standing |
| OP-M10 | Adopt named industry tools by default instead of building them. | spec-FEAT: FEAT-5 (partial) | none found | standing |
| OP-M11 | Times only from the clock command, claims only when checked, and a passed ETA is said as missed. | spec-FIND: FIND-3 (partial) | none found | standing |
| OP-M12 | Never hand the owner a session chore; prevent the send cap from being hit, never route around it through another session, and ask the owner once. | spec-OPER: OPER-6 (exact) | mentioned only: skills/workflow-monitoring/scripts/unattended.py (it warns when the send cap is near) | standing |
| OP-M13 | Archive merged workers and keep one spare on the first machine; new sessions need the owner. | spec-OPER: OPER-4 (partial) | mentioned only: row hands-off-archive (archiving is asserted, the spare is not) | standing |
| OP-M14 | The owner's own typed words in this session count for the safety classes with the owner flag; a relay from another session does not. | spec-OPER: OPER-2 (exact) | named check: skills/workflow-delivery/scripts/start_answer.py | standing |
| OP-M15 | Before accepting a plan record, check that each review read the head: its input sha and VERDICT lines, not only the red-team sha. | spec-REVW: REVW-2 (partial) | mentioned only: skills/workflow-delivery/scripts/reads.py | standing |
| OP-M16 | Workers run on the lowest-cost model at low effort; weaker steps are flagged to the operation. | spec-MEANS: MEANS-2 (partial) | none found | standing |
| OP-M17 | The heavy-job cap is dropped: only free memory at or above the start line rules a heavy job start. | spec-MACH: MACH-5 (partial) | named check: row mem-start-line-held | standing |
| OP-M18 | Kill per process id and verify with ps; a silent failed kill once left a heavy run going. | none: a new requirement would go on spec-MACH | none found | standing |
| OP-M19 | Ask the operation before any outward action, such as closing a pull request, without a go, even one a standing rule names. | spec-ACCS: ACCS-5 (partial) | none found | standing |
| OP-M20 | Read every idle worker's last event: a worker's question can end its turn unseen. | none: a new requirement would go on spec-OPER | none found | standing |
| OP-M21 | No leak-reader pairs before the first commit; the private-name scan and what-only commit messages stay. | spec-SCAN: SCAN-1 (partial) | mentioned only: skills/workflow-delivery/scripts/private.py (the scan and message check stay; the no-pairs half is not asserted) | standing |
| OP-M22 | Send a stop question to the operation session as a message too, not only in closing text. | none: a new requirement would go on spec-OPER | none found | standing |
| OP-M23 | Say pass only from a full run, naming the exact command; call a partial run partial. | spec-PRTS: PRTS-3 (partial) | none found | standing |
| OP-M24 | Check the gh rate limit before bulk fetches and keep a floor. | spec-OPER: OPER-6 (partial) | mentioned only: skills/workflow-regression/scripts/actions.py (it stops a cleanup on a rate limit) | standing |
| OP-M25 | Do not print the untracked leak hook; report its structure only. | spec-SCAN: SCAN-4 (partial) | none found | standing |
| OP-M26 | The console session's nudges are never the owner's approval or a top decision; other asks go to the operation. | spec-OPER: OPER-2 (exact) | none found | standing |
| OP-M27 | A reader's temporary copy comes from git archive or git worktree add, never a copied worktree, which shares the original's head. | none: a new requirement would go on spec-REVW | none found | standing |
| OP-M28 | Queue only a mergeable head; a conflicting pull request gets auto-merge armed, so check autoMergeRequest. | none: a new requirement would go on spec-QUEUE | mentioned only: skills/workflow-release/scripts/merge.py (a mergeable check, not the queue-entry rule) | standing |
| OP-M29 | After gh merge, check the queue entry; a conflicting pull request gets auto-merge armed, not queued, so disable it. | none: a new requirement would go on spec-QUEUE | none found | standing |
| OP-M30 | A safety class marked auto-approved by the tool is not approved; hold and tell the operation. | spec-SAFE: SAFE-2 (exact) | mentioned only: skills/workflow-delivery/scripts/dlf.py | standing |
| OP-M31 | Name approved files by sha and record number, not by path; grep drafts for the home-path prefixes. | spec-SCAN: SCAN-1 (partial) | mentioned only: skills/workflow-delivery/scripts/private.py | standing |
| OP-M32 | When talking with the owner, use the owner's own name for the service, never a generic word for it. | none: a new requirement would go on spec-FEAT | none found | standing |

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

