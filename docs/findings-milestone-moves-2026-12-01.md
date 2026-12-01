# template v1.1.0 · findings task · milestone-moves goal: the v1.2.0 list of the 20 LATER findings and the moves of the open v1.1.0 issues (findings-milestone-moves, task 29), read 2026-12-01 20:42Z

Built for the findings task (task 29), goal findings-milestone-moves. Sources, all read-only: the rulings page `docs/findings-rulings-batch-2026-12-01.md` on the findings-rulings branch (head ea1492489d64, page sha b0cd639341eb), the live milestone v1.1.0 (gh, read-only, 2026-12-01 20:42Z) and the batch page `docs/v110-open-issues-batch-2026-12-01.md`. The owner's words: o1282 (rulings as recommended), o1283 ("open issues as recommended") and, for done line 2 of this goal, o1284: "milestone-moves line 2: met when every open finding and every open v1.1.0 issue is named with its why". The console's records: C1124 and C1129 (the shape and the issue routes), C1134 (the move and close routes). **Nothing on this page was written to GitHub by this goal.** Every write (the list issue, the milestone, the moves, the closes) is run by the operation session through the loop's tools, dry run first.

## 1. The one list issue (filed by the operation session)

One issue on the v1.2.0 list, not twenty: a deliberate departure from the tool's one-issue-per-finding habit (console C1124, C1129). The tool files it on the "Backlog: Other" milestone (it cuts titles at 90 characters and adds a "Found by" line itself), then it is moved to v1.2.0. Order of the operation's commands, each dry run first: `milestone.py new v1.2.0 --live` (the NEW milestone; not the closed "v1.2"), then `mailbox.py finding "v1.2.0 list: the 20 LATER v1.1.0 findings" --feature Other --found C1124 --text <the body below> --owner-words o1282`, then `milestone.py move <the filed issue number> v1.2.0`.

The body text, copied by hand from section 2 and compared by script byte for byte with it (see section 8):

```text
template v1.1.0 · findings task · milestone-moves goal: the 20 findings carried to the v1.2.0 list, each with its why (findings-milestone-moves). A5 (codex toy flow, finding 10) stays open and is not listed. A14 and A17 are marked confirm, then fixed by #5965; A23 is marked test loosened: rule before v1.2.0.
- A10 · the gate that promotes main to production (v110-production-gate, finding 10, plan): wire the settings check into a health row (no existing goal found); why: a defect is still open: a missing setting stays silent until someone runs the check by hand
- A12 · the gate that promotes main to production (v110-production-gate, finding 14, plan): the first push-to-main run of quick-checks is the proof; why: the finding's own condition (main passes both) is unproven locally, so no bare ACCEPT
- A13 · the gate that promotes main to production (v110-production-gate, finding 16, plan): same follow-up as A10; why: the detective parts depend on someone looking
- A14 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 4, plan): confirm, then fixed by #5965; confirm in the current code (the reshaping goal came later); why: the gate refuses skipped required checks, but a later goal reshaped that pull request and the end of the finding is cut
- A15 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 7, plan): the choice is now owned by the goal that runs only the rows a pull request reaches (v110-pr-reached-rows-3); why: the merged behaviour was overwritten, so done line 2 held only for a while
- A17 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 16, plan): confirm, then fixed by #5965; confirm in the current code (the reshaping goal came later); why: the merge gate reads the local skips-run result, but how the claim is filled after the later change was not read
- A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 7, review): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed
- A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 14, review): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed
- A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 22, qa): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed
- A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 9, review): write the carried goals before the cut; why: both entries are open and block the cut
- A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 16, review): write the carried goals before the cut; why: both entries are open and block the cut
- A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 24, qa): write the carried goals before the cut; why: both entries are open and block the cut
- A20 · moving the requirement text into the spec pages (v110-spec-in-2, finding 11, review): a goal rewrites loop-files.md; why: the old promise is still stated and nothing checks it
- A20 · moving the requirement text into the spec pages (v110-spec-in-2, finding 18, review): a goal rewrites loop-files.md; why: the old promise is still stated and nothing checks it
- A21 · moving the requirement text into the spec pages (v110-spec-in-2, finding 31, qa): needs the owner's ruling (version series); why: the version series needs the owner's ruling before the cut
- A21 · moving the requirement text into the spec pages (v110-spec-in-2, finding 35, review): needs the owner's ruling (version series); why: the version series needs the owner's ruling before the cut
- A22 · moving the requirement text into the spec pages (v110-spec-in-2, finding 26, qa): read the pull request that carries commit 573227876, then rule FIXED BY it; why: the code now checks the tag on origin, the defect the finding named
- A23 · moving the requirement text into the spec pages (v110-spec-in-2, finding 33, qa): test loosened: rule before v1.2.0; no goal covers it; why: the finding says not done and nothing changed; never a bare ACCEPT
- A24 · moving the requirement text into the spec pages (v110-spec-in-2, finding 37, review): why: the finding says not fixed and its text is cut
- A25 · moving the requirement text into the spec pages (v110-spec-in-2, finding 2, plan): needs the owner's reading; why: the owner's reading of old page was never ruled
```

Filed issue: **#6032**, read back with gh at 2026-12-01 20:56Z: OPEN v1.2.0. The tool wrote the body on one line, with the list joined by spaces, a hidden marker line first and a Found-by line last; the text, read back without changes except that trailing blank lines are left off, is:

```text
<!-- loop-ops-finding e353917ad65f -->

template v1.1.0 · findings task · milestone-moves goal: the 20 findings carried to the v1.2.0 list, each with its why (findings-milestone-moves). A5 (codex toy flow, finding 10) stays open and is not listed. A14 and A17 are marked confirm, then fixed by #5965; A23 is marked test loosened: rule before v1.2.0. - A10 · the gate that promotes main to production (v110-production-gate, finding 10, plan): wire the settings check into a health row (no existing goal found); why: a defect is still open: a missing setting stays silent until someone runs the check by hand - A12 · the gate that promotes main to production (v110-production-gate, finding 14, plan): the first push-to-main run of quick-checks is the proof; why: the finding's own condition (main passes both) is unproven locally, so no bare ACCEPT - A13 · the gate that promotes main to production (v110-production-gate, finding 16, plan): same follow-up as A10; why: the detective parts depend on someone looking - A14 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 4, plan): confirm, then fixed by #5965; confirm in the current code (the reshaping goal came later); why: the gate refuses skipped required checks, but a later goal reshaped that pull request and the end of the finding is cut - A15 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 7, plan): the choice is now owned by the goal that runs only the rows a pull request reaches (v110-pr-reached-rows-3); why: the merged behaviour was overwritten, so done line 2 held only for a while - A17 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 16, plan): confirm, then fixed by #5965; confirm in the current code (the reshaping goal came later); why: the merge gate reads the local skips-run result, but how the claim is filled after the later change was not read - A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 7, review): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed - A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 14, review): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed - A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 22, qa): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed - A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 9, review): write the carried goals before the cut; why: both entries are open and block the cut - A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 16, review): write the carried goals before the cut; why: both entries are open and block the cut - A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 24, qa): write the carried goals before the cut; why: both entries are open and block the cut - A20 · moving the requirement text into the spec pages (v110-spec-in-2, finding 11, review): a goal rewrites loop-files.md; why: the old promise is still stated and nothing checks it - A20 · moving the requirement text into the spec pages (v110-spec-in-2, finding 18, review): a goal rewrites loop-files.md; why: the old promise is still stated and nothing checks it - A21 · moving the requirement text into the spec pages (v110-spec-in-2, finding 31, qa): needs the owner's ruling (version series); why: the version series needs the owner's ruling before the cut - A21 · moving the requirement text into the spec pages (v110-spec-in-2, finding 35, review): needs the owner's ruling (version series); why: the version series needs the owner's ruling before the cut - A22 · moving the requirement text into the spec pages (v110-spec-in-2, finding 26, qa): read the pull request that carries commit 573227876, then rule FIXED BY it; why: the code now checks the tag on origin, the defect the finding named - A23 · moving the requirement text into the spec pages (v110-spec-in-2, finding 33, qa): test loosened: rule before v1.2.0; no goal covers it; why: the finding says not done and nothing changed; never a bare ACCEPT - A24 · moving the requirement text into the spec pages (v110-spec-in-2, finding 37, review): why: the finding says not fixed and its text is cut - A25 · moving the requirement text into the spec pages (v110-spec-in-2, finding 2, plan): needs the owner's reading; why: the owner's reading of old page was never ruled

Found by C1124 (operation layer).
```

## 2. The 20 LATER findings, by name with their why

The one block below is the finding block of the body. Each line gives the finding's id on the rulings page, the work its goal does and the goal id, the finding number and the stage that raised it, then the reason. The operation session closed these 20 findings through the tool on the owner's ruling (o1282); each is carried to the list and named here with its why.

- A10 · the gate that promotes main to production (v110-production-gate, finding 10, plan): wire the settings check into a health row (no existing goal found); why: a defect is still open: a missing setting stays silent until someone runs the check by hand
- A12 · the gate that promotes main to production (v110-production-gate, finding 14, plan): the first push-to-main run of quick-checks is the proof; why: the finding's own condition (main passes both) is unproven locally, so no bare ACCEPT
- A13 · the gate that promotes main to production (v110-production-gate, finding 16, plan): same follow-up as A10; why: the detective parts depend on someone looking
- A14 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 4, plan): confirm, then fixed by #5965; confirm in the current code (the reshaping goal came later); why: the gate refuses skipped required checks, but a later goal reshaped that pull request and the end of the finding is cut
- A15 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 7, plan): the choice is now owned by the goal that runs only the rows a pull request reaches (v110-pr-reached-rows-3); why: the merged behaviour was overwritten, so done line 2 held only for a while
- A17 · the fast GitHub test run for pull requests (v110-quick-github-tests, finding 16, plan): confirm, then fixed by #5965; confirm in the current code (the reshaping goal came later); why: the merge gate reads the local skips-run result, but how the claim is filled after the later change was not read
- A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 7, review): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed
- A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 14, review): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed
- A18 · moving the requirement text into the spec pages (v110-spec-in-2, finding 22, qa): needs the owner's own typed words; why: the gap is open and the finding says the owner's typed words are needed
- A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 9, review): write the carried goals before the cut; why: both entries are open and block the cut
- A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 16, review): write the carried goals before the cut; why: both entries are open and block the cut
- A19 · moving the requirement text into the spec pages (v110-spec-in-2, finding 24, qa): write the carried goals before the cut; why: both entries are open and block the cut
- A20 · moving the requirement text into the spec pages (v110-spec-in-2, finding 11, review): a goal rewrites loop-files.md; why: the old promise is still stated and nothing checks it
- A20 · moving the requirement text into the spec pages (v110-spec-in-2, finding 18, review): a goal rewrites loop-files.md; why: the old promise is still stated and nothing checks it
- A21 · moving the requirement text into the spec pages (v110-spec-in-2, finding 31, qa): needs the owner's ruling (version series); why: the version series needs the owner's ruling before the cut
- A21 · moving the requirement text into the spec pages (v110-spec-in-2, finding 35, review): needs the owner's ruling (version series); why: the version series needs the owner's ruling before the cut
- A22 · moving the requirement text into the spec pages (v110-spec-in-2, finding 26, qa): read the pull request that carries commit 573227876, then rule FIXED BY it; why: the code now checks the tag on origin, the defect the finding named
- A23 · moving the requirement text into the spec pages (v110-spec-in-2, finding 33, qa): test loosened: rule before v1.2.0; no goal covers it; why: the finding says not done and nothing changed; never a bare ACCEPT
- A24 · moving the requirement text into the spec pages (v110-spec-in-2, finding 37, review): why: the finding says not fixed and its text is cut
- A25 · moving the requirement text into the spec pages (v110-spec-in-2, finding 2, plan): needs the owner's reading; why: the owner's reading of old page was never ruled

A5 (codex toy flow, finding 10) is carved out: it stays open on its goal and is not on the list.

## 3. The 15 open v1.1.0 issues that move to v1.2.0 (the operation runs `milestone.py move <n> v1.2.0` over this set)

| Issue | Title | Why it moves |
|---|---|---|
| #5903 | Re-running a single regression shard makes rows fall between partitions | seen once (2026-11-24) and worked around by re-running all shards; not blocking the cut |
| #5901 | v110-make-room part A: follow-up lines from the review | review follow-ups, none a safety, privacy or done-line finding |
| #5900 | pr-commit-scope runs at about 200 s on main (its row limit) | borderline row, passes on main; fix wanted without raising the limit |
| #5899 | Task first (v110-tsk-1): review findings left for a later goal (other class; safety and privacy ones were fixed) | the issue says these are left for a later goal |
| #5897 | v110-make-room part A: follow-up lines from the plan review | plan-review follow-ups, none a safety, privacy or done-line finding |
| #5892 | v110-cbs-asz: review follow-ups and one stated limit (settle at the v1.1.0 cut) | the limit was accepted earlier by the owner's record; the rest are follow-ups, none a safety, privacy or done-line finding |
| #5890 | v110-tsk-1: accepted red-team breaks (settle at the v1.1.0 cut) | the breaks were accepted for v1.1.0 on the owner's record, to settle at the cut |
| #5885 | DLF-1 follow-up: bound continuation by how hard a step is to reverse | the issue itself says "not in v1.1.0 ... for a later release" |
| #5884 | docs.py audit rewrites generated figures of rows the goal did not touch | a goal's diff picks up unrelated figure changes unless reverted by hand; no data lost |
| #5882 | CI time variance: tables-prep-151 and red-race-135 cut on #5880's first run | a slow runner, not a code fault; rows passed on rerun |
| #5879 | Stored confidence figures do not refresh until a later fix (HLT-2, DOC-25) | the owner accepted this for now (owner record o905); the issue says settle at or before the cut |
| #5878 | Releases from v1.0.113 onward have no release note (main) | existing gaps on main, not caused by an open goal; each needs a changelog section or a GitHub release note |
| #5873 | Seven rows fail only in local lanes that use the real HOME and live loop state | they pass on GitHub; the fix is the lane-home-isolation goal; the rows are on the known list |
| #5868 | lanes-trace kept out of PR shards for v110-fast-cut (deferred) | the issue says it is settled by the pr-rows-under-limit goal or at the cut; the nightly run still runs it |
| #5867 | tables-prep-151 row limit raised for v110-fast-cut (deferred) | the issue says it is settled by the pr-rows-under-limit goal or at the cut; command and assertions unchanged |

## 4. The 8 issues that close when the pull request merges to main

These lines go into the goal's pull request notes; they close only on merge, nothing is closed by hand and no comment is posted by hand.

| Issue | Title | Line for the pull request notes |
|---|---|---|
| #5860 | Deferred red-team breaks: v110-fast-steps-2 (Task 1 deliver-first) | Closes #5860 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282; no fix named) |
| #5863 | Deferred red-team breaks: retired-stays-retired (Task 1 deliver-first) | Closes #5863 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282; no fix named) |
| #5877 | Deferred red-team breaks: wiki-commit-front-files (Task 1 deliver-first) | Closes #5877 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282; no fix named) |
| #5881 | Deferred red-team breaks: v110-tsk12-14-text (Tasks 12-14 deliver-first) | Closes #5881 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282; no fix named) |
| #5886 | Deferred red-team breaks: v110-cbs-asz (Tasks 12-14 deliver-first) | Closes #5886 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282; no fix named) |
| #5887 | Deferred red-team breaks: v110-dlf-1 (Tasks 12-14 deliver-first) | Closes #5887 (the owner's ruling to accept the deferred breaks as bookkeeping, o1282; no fix named) |
| #5898 | goal.py record auto-approves a PENDING line that names an owner question | Closes #5898 (fixed by #6025, o1283) |
| #5876 | Plan step for goal wiki-commit-front-files ran through the review skills one by one, not through autoplan | Closes #5876 (o807, o1283) |

## 5. The 11 issues that stay on v1.1.0, each with its why

| Issue | Title | Status | Why |
|---|---|---|---|
| #5861 | Deferred red-team breaks: v110-fast-reads-decl (Task 1 deliver-first) | held: owner rules after merge | the goal has not merged; rule after its merge |
| #5862 | Deferred red-team breaks: gate-refuses-stubs (Task 1 deliver-first) | held: owner rules after merge | the goal has not merged; rule after its merge |
| #5864 | Deferred red-team breaks: later-steps-plan-gate (Task 1 deliver-first) | held: owner rules after merge | the goal has not merged; rule after its merge |
| #5865 | Deferred red-team breaks: v110-fast-checks (Task 1 deliver-first) | held: owner rules after merge | its run was moved and not merged; confirm where the work went, then rule |
| #5866 | Deferred red-team breaks: v110-fast-ci-2 (Task 1 deliver-first) | held: owner rules after merge | its run was moved and not merged; confirm where the work went, then rule |
| #5869 | Deferred red-team breaks: pr-rows-under-limit (Task 1 deliver-first) | held: owner rules after merge | the goal has not merged; rule after its merge |
| #5874 | Deferred red-team breaks: lane-home-isolation (Task 1 deliver-first) | held: owner rules after merge | the goal has not merged; rule after its merge |
| #5875 | Deferred red-team breaks: main-green-after-fast-cut (Task 1 deliver-first) | held: owner rules after merge | the goal has not merged; rule after its merge |
| #5895 | codex-key-commands fails on main in a clean environment (cause not yet known) | kept on v1.1.0 | owed before the cut: the codex-key-commands row fails on main in a clean environment, cause not yet known |
| #5893 | v110-dlf-1: review follow-ups and one security note (settle at the v1.1.0 cut) | kept on v1.1.0 | the review follow-ups include a security note to settle before the cut |
| #5883 | Release step picks an existing tag: VERSION says 1.0.112, tags run to v1.0.168 | kept on v1.1.0 | the release step picks an existing tag; the cut is blocked until this is fixed |

## 6. The open findings, each with its why

Read through the tool's finding reader (`outcomes.findings`), 2026-12-01 20:42Z: six Mac findings and the PC's two stay open (the 25 findings the owner ruled on o1282 were closed by the operation session; 20 of them are the list above).

| Finding | Goal and number | Why it stays open |
|---|---|---|
| A1 | the follow-up on rows that went red after untested merges (v110-after-untested-proof, finding 3) | the goal has not merged; rule after its merge |
| A2 | the follow-up on rows that went red after untested merges (v110-after-untested-proof, finding 5) | the goal has not merged |
| A3 | the follow-up on rows that went red after untested merges (v110-after-untested-proof, finding 7) | the goal has not merged; the filing waits for operation and the console |
| A5 | the codex test reading its flow file (v110-codex-toy-flow, finding 10) | both edits follow the generator and stay exact, but the 30 to 45 change depends on a limit raised elsewhere that was not read |
| A7 | the console's evidence records (v110-console-records, finding 5) | the goal has not merged; its own text says it is a plain scope choice, not a safety class and not a promise change, so the owner may move it to the console |
| A8 | the console rule that gates every step (v110-console-rules, finding 4) | the goal has not merged; the operation session must decide its scope |
| P1 | the system map pictures (v110-system-map-2, finding 4) | its goal merged; the finding is on the owner's morning list with no record: Done line 2 with two pictures: both show every feature, so each page sits in two boxes. This plan reads "in no box… |
| P2 | the system map pictures (v110-system-map-2, finding 8) | its goal merged; the finding is on the owner's morning list with no record: Done line 3's marks reach a spec box only through its page file or a `path` row (docs.tsv has no spec rows).… |

## 7. States (what is true when)

| State | v1.1.0 open issues | Read or predicted |
|---|---|---|
| Before the writes | 34 | read 2026-12-01 20:42Z (gh) |
| After the 15 moves and the list issue's filing | 19 (the 8 closes still open, 8 held, 3 kept) | predicted until the operation's re-read; recorded here after it |
| After this pull request merges | 11 (8 held, 3 kept) | predicted until the merge |

No state is written as true before it is. v1.2.0 then holds the 15 moved issues and the list issue (16).

## 8. Checked by script

Run before this page was committed: 20 finding lines, ids A10,A12,A13,A14,A15,A17,A18,A19,A20,A21,A22,A23,A24,A25, A5 absent: True; 34 issues = 15 moves + 6 + 2 closes + 8 held + 3 kept, equal to the live milestone set: True; each of the 20 goal and finding numbers appears in its row of the rulings page: True; the body's finding block equals section 2's block byte for byte: True.
