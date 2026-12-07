# Template v1.2.0 goal G1 (source #6073 "Delivered as written in code", also #6032 where it bears): at merge a fresh reader lists every gap between the delivered change and what was written, and a gap list is produced before the release cut.

- Slug: v120-merge-gap-fresh-reader-2
- Review: one
- Touches: skills/workflow-delivery/scripts/outcomes.py, skills/workflow-release/scripts/cutcheck.py, skills/workflow-release/scripts/release.py, skills/workflow-delivery/SKILL.md, dev/toy/test-merge-gap-reader.sh, .loop/regression.tsv, skills/workflow-release/scripts/merge.py, skills/workflow-release/scripts/merge_steps.py, skills/workflow-delivery/scripts/gaps.py, dev/toy/gapfix.py, dev/toy/test-autorelease.sh, dev/toy/test-delivery-release.sh, dev/toy/test-dlf-merge.py, dev/toy/test-goal-release.sh, dev/toy/test-merge-refused.py, dev/toy/test-release.sh, dev/toy/test-review-hold.py, dev/toy/test-rows.sh, dev/toy/test-tag-refused.py
- ETA: 600 active minutes (estimate 480m plus a 25% margin)

## The rule

Requirements GOAL-8, TASK-4, REVW-2, REVW-3, DCID-2, DCID-3, DCID-7 and RED-7 of #6073: a goal does not merge until a reader who has not seen the build has checked the delivered change against the written requirements, plan and issue and listed every gap, the result is recorded on the pull request, and a gap list covering all merged goals exists before a release cut. A gap is a line, never a stop, except a gap marked safety or privacy (DCID-7, RED-7): recording it does not block delivery; only a missing reader record at merge, or a missing gap list at the cut, does.

## Who keeps it today

- Review as a step: a reviewer runs in the delivery flow, but nothing tests that it started with no session context (REVW-2) or that its reply is recorded on the pull request (REVW-3).
- Fresh reader for findings only: outcomes.py (line 259, `--reader`) takes a fresh reader's reply ending `VERDICT: FIXED`, for one finding at a time, never for the whole change.
- Before the cut: cutcheck.py prints skipped and light checks across goals; it lists no requirement gaps. The v1.1.0 gap list was written by hand by the console.
- Spec-change issues (DCID-3) and the PR record list (DCID-2) are kept by a person today.

## Tool that will enforce it

1. A merge-time record in outcomes.py: `--gap-reader REPLY` accepts a reply with one `GAP:` line per gap or `GAPS: none`, ending `VERDICT: READ`, plus the read-count result of goal v120-how-we-build-1's check for that head (G1 adds no count check of its own). The merge gate refuses a goal whose pull request has no such record for the head commit; a `GAP:` line never refuses, except one marked safety or privacy.
2. Gap lines are stored in a file committed on the branch (DCID-8) and listed on the pull request (DCID-2); a gap that changes a requirement text opens one spec-change issue (DCID-3). A gap marked safety or privacy is not stored on the branch or posted: it refuses the merge and is held for the owner.
3. cutcheck.py gains a gap list across the goals of a release (from those files), printed before the cut; release.py's cut procedure refuses when the list was not produced for the current set of merged goals.

## Tests (each seen RED first, then GREEN, on GitHub only)

Toy dev/toy/test-merge-gap-reader.sh, rows in .loop/regression.tsv:
- merge-no-reader-refused: merge with no reader record is refused (slip refused).
- reader-needs-count-check-result: both states. With goal v120-how-we-build-1's read-count check not on main, the gate records 'read-count: not present' and judges the reader record without it; with the check on main, a record whose check failed is not accepted and one whose check passed is. G1 only reads that result.
- gap-line-never-blocks: a reply with GAP lines (a gap not marked safety or privacy) is recorded and the merge proceeds (DCID-7).
- safety-gap-refuses-unposted: a reply with a GAP line marked safety or privacy refuses the merge, and its text is written neither to the branch's gap file nor to the pull request; only that one is held.
- gap-list-before-cut: the cut with no gap list is refused; with one it proceeds.
- spec-change-issue-once: a gap on a requirement opens exactly one issue (dry-run form, no GitHub write).
- The defect-test rule and the printed-lines rule belong to goal G5; the touches-line rule belongs to goal v120-how-we-build-1. G1 reads those tools' results and keeps none of them itself.

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a pull request with no fresh-reader record for its head, then the merge gate refuses it; given a record whose head has a passing read-count check and any number of GAP lines, it passes, except a GAP line marked safety or privacy, which refuses the merge; its text is written neither to the branch's gap file nor to the pull request, only that one is held.
2. Given a fresh-reader record, then the merge gate accepts it only when goal v120-how-we-build-1's read-count check passed for that head; G1 adds no count check of its own. While that check is not on main, the gate records 'read-count: not present' on the record and judges the reader record without it; once it is on main, it is required.
3. Given a release with merged goals, then a gap list is printed before the cut and the cut is refused without it.
4. The standard package line.

## Search and adoption

- Repo: outcomes.py `--reader` (fresh reader per finding), cutcheck.py (pre-cut list), review.py in workflow-release, start_review.py. Adopted: all four are extended, none replaced.
- Online (one search, 2026-12): link-presence actions (validate-issues-over-pull-requests, pr-linked-issues-action, pr-compliance-action, pr-lint-action) only check that an issue is linked, not whether the change meets it; CodeRabbit's issue validation judges a diff against linked issues but is a hosted product that cannot run unattended inside this loop or record into our files. Not adopted. We build our own record and gate because no open-source action compares requirements to a diff and ours must write to the branch and gate the merge; the reader itself is a fresh agent, as outcomes.py already does.

## Estimate

480 active minutes: outcomes.py record and gate 150, cutcheck/release gap list 120, toy and rows with red runs 130, docs and review 80.

## Verify by hand

1. Open a pull request with no reader record and try the merge. Expect: refused.
2. Run the release cut with no gap list. Expect: refused.

## PR notes

<!-- Written by the goal's own tool when the goal runs. -->

Built from plan 9f6d99f7. B1: the Files line has 9 files (gaps.py added). B6 (build note): the PR text and any gap file are scanned with private.py before they are committed or posted; a hit refuses. Since the fix round, `gaps.py record` scans the ordinary gap text before it writes anything (GAP_PRIVATE), and merge.py's private check before the merge scans the branch diff, its commits, and the release notes built from commit subjects and Fixes lines.

Deviations from the plan: the command is `gaps.py record SLUG --file REPLY`, not `goal.py record SLUG gaps`, because goal.py is not in Touches; outcomes.py is not edited, so it does not dispatch to gaps.py.

Gap lines:
- (Superseded by the command form below.) B2: once goal v120-how-we-build-1's read-count tool is on the base, the gate refuses (GAP_READ_COUNT_ERROR) because its result format is not defined here; READ_COUNT_TOOL in gaps.py is a placeholder path to be joined with that goal.
- B3: the toy tests gaps.py directly and greps that merge.py and release.py call it; it does not run a real merge or cut, and the batch path is gated in merge.py before machines.batch, not inside it.
- B4: the spec-change issue is a dry-run key (requirement and goal), never opened here; opening it is a GitHub write left to the operation.
- B7: .loop/START.md is not regenerated by this goal (not in Touches); the docs audit may flag it.
- B8: nothing in this goal wires the gap list into an automatic step; `gaps.py list` or `cutcheck.py --gaps` is run before the cut.
- Gap 7: the plan says the cut's merged set comes from merge-commit subjects and the last release tag; the code uses gap-file blob ids and merge-commit ancestry.
- Using gaps.py in place of outcomes.py (see Deviations) is a gap line, not a break.
- (Superseded by the command form below.) A read-count answer whose `passed` is truthy but not True refuses as FAILED (GAP_READ_COUNT_FAILED), not as ERROR.
- A hold's key is its class plus the reply line number.
- `cutcheck.py --gaps` writes the mark without fetching.
- Toy case 11 only greps the wiring; it does not run merge.py or release.py.
- The hold record keeping no hash (only class and line number) is a fix made after the plan (pass 3 finding 9); the plan's "hash only" text predates it.
- Fixes after the console's read: `count_state` runs the base's blob of READ_COUNT_TOOL (`git show`), not the working tree, and an unreadable blob refuses GAP_READ_COUNT_ERROR; merge.py's batch path refuses a failed `git fetch` (GAP_FETCH_ERROR, via `gaps.fetch_branch`). Toy cases 4g and 12.
- (Superseded by the command form below.) The read-count tool runs via exec with no `__file__` and no package context, so a tool that uses them refuses GAP_READ_COUNT_ERROR; to be joined with goal v120-how-we-build-1 (the tool is not on the base yet).
- (Fixed later: the call is now inside the try.) `count_state`: the `git show` call sits outside the try, so a blob that does not decode in the locale, or a 60 s timeout, ends in a traceback rather than a clean GAP_READ_COUNT_ERROR (it still fails closed).
- Toy case 12 calls `gaps.fetch_branch` directly, not through merge.py; it does not exercise the `gap_refusal` catch or the batch exit path (case 11 only greps the wiring).
- gaps.py's module docstring does not say that `__file__` is unavailable in the exec'd read-count tool.
- The read-count check is a command, not a function: the base's blob is written to a fresh temp file and run as `python3 -I <file> TOP SLUG HEAD`, and it prints ONE line, `PASSED <text>` or `FAILED <text>`, exit 0 (nothing is exec'd or compiled; anything else refuses GAP_READ_COUNT_ERROR, FAILED refuses GAP_READ_COUNT_FAILED). The tool of goal v120-how-we-build-1-2 must meet this contract; the join is issue 6121 on milestone v1.2.0. This replaces the function form named in the lines above.
- After the first red run: cutcheck.py loads gaps with `importlib.import_module` (the form it uses for sizing), release.py passes its base to the cut gate without a second `origin/`, and merge.py checks COVER_NOBATCH before the batch fetch.
- Older toys that merge or cut now go through the new gates: `dev/toy/gapfix.py` records a `GAPS: none` reader reply at the goal's head (commits and pushes the gap file) and makes the gap list before a cut; test-tag-refused.py stands in the gap list gate as it does the docs and criteria checks. No assertion of those toys was changed. Their `# reads:` lines do not name gapfix.py, and the toys were not run (GitHub only).
- Fix series after the full run: the six regression rows' goal field is a requirement id (DCID-7, DCID-3) or a done line (`:1`, `:2`, `:3`); the seven How-to pages were read against the changed code and still hold (none names the merge or cut gates; the Delivery page's "built-in refusals still apply" already covers a refusal for a missing reader record), and are re-stamped by lines in `.loop/kept/v120-merge-gap-fresh-reader-2.tsv`, not by a text change; `.loop/START.md` is hand edited (the `gaps` ask added to each delivery row), not rendered, since no tool was run locally; the toys test-merge-gap-reader.sh (USERPROFILE), test-release-gate.py (freeze leg) and test-statuses.sh (wikehead case: the reader record is pushed first and is the lane's head, then the wiki commit) record a reader reply before their merge, with no `want` line changed.
- test-rows.sh's `$rel cut` refusal checks would pass for the wrong reason if gapfix itself failed (its output is not checked); `gapfix.git()` ignores the return codes of its commit and push; the toys' `# reads:` lines do not name gapfix.py.
- The line "the Release page holds its live requirements (REL-3, REL-12, REL-13 ...)" of test-release-gate.py is a `major`-leg check; the row rel-open-issue-refused does not run that leg, so the line prints FAIL without failing the row (the known red rel-major-refused, #5796). Not fixed in this goal.
- Slip: eleven paths (START.md, test-statuses.sh, test-release-gate.py, regression-relevel.tsv and seven How-to pages) were added to the goal file's Touches line by hand in commit 69cd59c35, in addition to `goal.py touches` (which writes the run record). The line is back to its text at the main merge; the tool's record is the source, and the next record's sync_touches writes the tool's line.
No test ran locally; the toy runs on GitHub only.
- idea and plan steps recorded after the fact from the accepted plan
- CHECK lines written after the fact from the run folder
- Pass 3 findings left as gap lines: 3 (the record is a file beside the run record, not committed on the branch); 6 (the byte sizes of gaps.py, merge.py and release.py are under 20 KB here, not checked by the GitHub package check); 7 (what the cut checks: the gap files under .loop/gaps/ on the base ref, listed by name and blob id (gaps.py:251-258); `gaps.py list` marks a hash of those pairs, and the cut refuses when the mark differs from the base's current pairs (gaps.py:330); it also lists a goal whose run record says release merged or cut, with a pull request and no gap file on the base, by reading the pull request's merge commit with gh (gaps.py:304-305) and refusing when that commit is not an ancestor of the commit that added gaps.py (gaps.py:309-311); an unreadable merge commit is listed as unreadable (gaps.py:306-307); a shallow clone or an ancestry error refuses (gaps.py:291-292, 310); this second check starts only once gaps.py is on the base (gaps.py:287-290). It reads no commit subject and no release tag); 10 (a hold clears with an owner record id that the operation session writes; this goal has no tool that enters owner words); 14 (a held goal sits refused at merge with GAP_HELD; this goal adds no board state for it); 15 (the spec-change issue is a dry-run key; its live path is not built or tested); 16 (the ETA line of the goal file was rewritten by goal.py new to 320 and restored to 600 in a later commit; the run record keeps 320).
- GitHub side of 2: a pull request that GitHub auto-merges or queues before merge.py runs is not stopped by this gate; the gate would need to be a required status check. merge.py refuses a queue when merge_queue is on, and, since the fix round, refuses any gap refusal while auto-merge is armed and says to turn it off (GAP_AUTOMERGE).
- Kill switch (from 5): there is no setting that bypasses the gap gate, so a bug in it blocks every merge, including the fix to it; a good record with a CRLF gap file is tested.
- release.py is 20,350 bytes, 130 bytes under the 20,480 cap.
- Fix round (review at bc27013a, FAIL): a refused `gaps.py record` turns off auto-merge on the goal's own pull request (`gh pr merge PR --disable-auto`) and says so; merge.py refuses any gap refusal while auto-merge is armed and says to turn it off (GAP_AUTOMERGE); the ordinary gap text is checked before anything is written: a home path, a private-name hit or a broken scan refuses (GAP_PRIVATE), printing counts only. Toy cases 1b, 1e, 1f, 4 (c4h), 5b, 5c.
- Hand-arm escape: the tool never arms auto-merge. A pull request armed by hand before any refusal, or pushed to after arming (GitHub keeps it armed), can be merged by GitHub without the gate; only a required status check closes that, a repo setting for the owner. No guard is added to the pr step (goal_steps.py is outside Touches).
- Queue base drift: under the repo's merge-queue rule the gate runs at the pull request's head, not on the base the queue merges it onto.
- REQ in gaps.py also matches tokens such as UTF-8 and SHA-256, so a gap naming them prints a spurious dry-run SPEC_CHANGE_ISSUE key.
- At record time, a missing or off private-name list (as on GitHub's runner) means the gap-text check covers home folders only (a system path does not refuse, DCID-7); the committed gap file still goes through the push check, which refuses a missing list, before it leaves the machine.
- The batch path passes no armed state to the gap gate, so a batch refusal carries no GAP_AUTOMERGE note; merge-path pull requests never batch.
- merge.py does not scan the pull request's title or body on GitHub.
- GAP_REPLY_EMPTY and GAP_HOLD_NONE have no toy case.
- Gap lines for the merge-call row defect-5609-one-merge-path and its review:
  - arguments built in a variable;
  - other spacing;
  - a call split across lines, by any break splitlines() honours (newline, form feed, \x0b, \x1c-\x1e, \x85, U+2028/9);
  - the argument list changed after it is written (slice, filter, %-fill);
  - the empty word after "(";
  - hits folded by basename;
  - Delivery's "Review is the only gate" does not name the fresh-reader gap record.
  - Delivery's 'refuses to merge only for a wiki page its own diff made stale' does not name the gap record's refusals (GAP_PRIVATE among them).
