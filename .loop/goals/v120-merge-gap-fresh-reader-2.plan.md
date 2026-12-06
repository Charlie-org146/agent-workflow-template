# Plan notes: v120-merge-gap-fresh-reader-2

## ETA record

goal.py new wrote `- ETA: 320 active minutes (estimate 256m plus a 25% margin)`. Cause: fit_budget.eta_line(fields) prints the figure the monitor's eta_new computed at freeze from the four done lines and the nine touched files; it does not know the scope the approved text carries. The approved text sets `- ETA: 600 active minutes (estimate 480m plus a 25% margin)`, and the commit after the freeze made the goal file byte-identical to it. If a later step rewrites the ETA, the build stops and reports.
## Checked against the code

All named files exist: outcomes.py (close/proven_fix hold the per-finding fresh reader), merge.py (merge_pr, where the gate refusals run), cutcheck.py (skipped, states, main), release.py (cmd_cut), .loop/regression.tsv, the delivery SKILL.md. dev/toy/test-merge-gap-reader.sh does not exist yet and is created here.

## Review round 1: what changed in this plan

Fixes the plan takes (the frozen goal file is not touched):
- Record key: the reader record names the head before the gap file is committed (`base head`); merge.py compares the PR head with the record's `base head` and accepts a difference only when it is the one commit that adds the gap file under `.loop/gaps/`; no other script's path list changes, so Touches is unchanged. The record also stores the gap file's blob hash, so an edit to the gap file after the read makes the record stale. A move of any other file, or a gap file whose blob differs from the stored hash, makes the record stale and the gate refuses `GAP_READER_STALE`.
- The gate covers every goal that has a pull request whose merge happens after this goal lands (not only one-review goals; goals merged before that are pre-G1, below), and reads the existing read record (reads.py) instead of adding a second place: the gap record is written beside it.
- Size: outcomes.py is at its byte cap, so the gap reader code goes in a new module skills/workflow-delivery/scripts/gaps.py (not in the 8 Files; added to Files below), and outcomes.py only dispatches to it.
- Names: command `goal.py record SLUG gaps --file REPLY`; codes `GAP_READER_MISSING`, `GAP_READER_STALE`, `GAP_HELD` (safety/privacy), `CUT_NO_GAP_LIST`; marker syntax is a line starting `GAP[safety]:` or `GAP[privacy]:`; any other `GAP:` line is ordinary only when it does not name safety or privacy: a line that names either word without the exact marker (for example `GAP (safety):` or a prose mention) is refused `GAP_MARKER_MALFORMED`, never stored as ordinary, and a malformed or missing last `VERDICT: READ` line is refused.
- Hold is recorded: a held gap writes a hold line (hash only) to the run record, so removing it from a re-run reply does not clear the hold, and a reworded gap does not clear a hold already recorded (the gate refuses while any hold line is open). A hold clears only at a new head, by the owner's word with its owner record id, recorded on the hold line as cleared (record id and head).
- Not-present read-count: judged by one named constant; an error reading the check refuses `GAP_READ_COUNT_ERROR`, only a missing-by-design check records `read-count: not present`.
- Cut: the list is a hash of the gap-file blobs of fix 7 (a)'s merged set; release.py cmd_cut compares it; a goal counts as pre-G1 only when its merge commit is an ancestor of the commit that adds gaps.py to the base branch (`git merge-base --is-ancestor`), not by a clock, never because its gap file is absent; a later goal with no gap file refuses `CUT_NO_GAP_LIST`; batch merges and `gh pr merge --auto` paths call the same gate (a test row for each).
- Spec-change issue key: the requirement ID plus slug, so a re-run on a new head opens none.
- Extra test rows: malformed final line, stale record after head move, mixed GAP and GAP[safety] lines, batch path, auto-merge path.

## Review round 1, fix 7: two checks (read in this worktree's origin/main code)

(a) The `release` field in run state. SET at goal.py:259 (`"release": args.release`, from `goal.py new --release`, the version such as v1.2.0; empty when `--release` is not given, as in the freeze command used for this goal). OVERWRITTEN later: start_review.py:254 (`"ask"`), release.py:117 (`"leave"`), release.py:137 (`"ask"`), release.py:389 (`"cut"`, with `release_version`), autorelease.py:102 (`"merged"`). READ: cutcheck.py:65 (`found.get("release") == release`), release.py:103, 125, 187 (as a status only), reverts.py:48, fit.py:275. cmd_cut (release.py:311) does NOT read the version: it reads only the status values. Consequence: the field cannot name "the goals of a release" once a goal has reached merge or cut, and this goal's own record has an empty value. So the cut's merged set is NOT taken from the run state's release field. It is taken from the gap files under `.loop/gaps/` committed on the base branch since the last release tag, plus a `no gap file` line for each goal merged in that span without one (found from the merge commits' subjects); the list is hashed over those blobs. Needing no new run-state field keeps goal.py out of Touches.

(b) "pre-G1" is keyed on ancestry, not on a missing file or a clock: a goal is pre-G1 only when its merge commit is an ancestor of the commit that adds gaps.py to the base branch (`git merge-base --is-ancestor`, which also gives the merge date); a goal merged after that with no gap file refuses `CUT_NO_GAP_LIST`. Test row: a post-G1 goal with its gap file deleted is refused, a pre-G1 goal with none passes.

## Build steps (in order)

1. Toy dev/toy/test-merge-gap-reader.sh with every row below, run on GitHub only; each row's red run recorded before its code change.
2. outcomes.py: `gap_reader()` parses a reply (`GAP:` lines or `GAPS: none`, last line `VERDICT: READ`), stores its sha256 with the head in the goal's decisions record; a line marked safety or privacy is held, never written to the gap file or the pull request.
3. Gap file .loop/gaps/<slug>.md, committed on the branch; the pull request text lists it; a gap on a requirement opens one spec-change issue (dry-run form tested, no GitHub write in tests).
4. merge.py: a gate refusal `GAP_READER_MISSING` when no record is for the PR head; a safety/privacy gap refuses; any other gap line passes. Reads the read-count result of goal v120-how-we-build-1 for the head; absent, it writes `read-count: not present` on the record and judges without it. No count code in G1.
5. cutcheck.py prints the gap list from the gap files of the release's goals; release.py cmd_cut refuses without a list produced for the current merged set.
6. Delivery SKILL.md: one command-map line per new command. Standard package line.

## Test for each done line (row seen red first, then green)

1. merge-no-reader-refused, gap-line-never-blocks, safety-gap-refuses-unposted (gap text absent from the gap file and the PR text).
2. reader-needs-count-check-result: both states (check not on main: note recorded and judged without it; on main: failed refused, passed accepted).
3. gap-list-before-cut: cut refused with no list, proceeds with one.
Each row that checks printed lines also needs the toy to exit 0, and a row for a defect issue names that issue; those rules are enforced by the tools of goals v120-how-we-build-1 and the defect-test goal, and G1 reads their results.

## What could break

The merge gate is used by every goal: a bug refuses every merge. Mitigation: the missing-record refusal is tested on the toy's own fixture repo only.

## Out of scope

The 12 skip rows and the regression_runs config route (cover.py, not in this goal's Touches): they belong to a later goal, not this one. The read-count check itself, the touches-line check, the defect-test rule, and any change to the 20 later v1.1.0 findings other than where they bear on the gap list.

Files: skills/workflow-delivery/scripts/outcomes.py, skills/workflow-delivery/scripts/gaps.py, skills/workflow-release/scripts/merge_steps.py, skills/workflow-release/scripts/merge.py, skills/workflow-release/scripts/cutcheck.py, skills/workflow-release/scripts/release.py, skills/workflow-delivery/SKILL.md, dev/toy/test-merge-gap-reader.sh, .loop/regression.tsv
Lines: 450
Gates: merge gate, cut procedure
Classes: none
