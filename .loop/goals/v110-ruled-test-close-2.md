# A path-matched test safety class can close as fixed when ruled (owner item 176, rec R via TD3084; re-frozen per TD3090 to accept console records; deliver-first v110-board-note-other-1): today finding-close refuses a fix for a class that matches by path, so a ruled test change has no close path.

- Slug: v110-ruled-test-close-2
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-delivery/scripts, dev/toy
- ETA: 390 active minutes (estimate 312m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a finding whose class is a test loosened or deleted, matched by its path, when goal.py finding-close --how fix names an approving record id (a console Cnnn record or an owner oNNNN record) that names this goal and the file, and a fresh reader's reply ending VERDICT: FIXED, then it closes as fix and records the record id.
2. Given the same finding with no record id, or an id not in the ledger, or a reader reply that does not end VERDICT: FIXED, then the close is refused and says which part is missing.
3. Given any other path-matched safety class, then nothing changes: it still closes only by drop or stop.
4. A toy shows lines 1 to 3, red first on the old code.
5. The standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

1. Run `python3 dev/toy/test-ruled-test-close.py`. Expect: ALL PASS, 64 PASS lines and no FAIL line.
2. In a throwaway repo, open a finding of a loosened test, then run `goal.py finding-close N --how fix ... --record Cnnn` with `LOOP_CONSOLE_RECORDS` naming a private file whose answer holds `APPROVES SLUG FILE`. Expect: CLOSED as fix, and the decision row carries the id and no record text.
3. Run the same with an owner-words id (`o123`) and with a bare `ANSWERED` answer. Expect: both refused, naming the reason.

## PR notes

Goal `v110-ruled-test-close-2` (deliver-first `v110-board-note-other-1`, owner item 176, recommendation R via TD3084, re-frozen per TD3090).

**What this changes.** `goal.py finding-close --how fix` refused any finding whose class matches by its path. A finding of "a test loosened or deleted" now closes as fixed only with `--record Cnnn`: a console record, read from the file named by `LOOP_CONSOLE_RECORDS` (never a committed path), whose answer field is ONLY `APPROVES SLUG FILE` tokens separated by "; " (text before, between or after them is refused, so "NOT APPROVES ..." does not approve), with a token for every file that still matches and for at least one of the finding's own files, plus the existing row, red run and a fresh reader's `VERDICT: FIXED`. Every other path-matched class keeps drop or stop only. The close records the id only: no record text reaches a refusal, a log, a decision row, a commit or this PR.

**Hunks.** `skills/workflow-delivery/scripts/ruled.py` (new: the record checks). `outcomes.py`: `findings()` keeps the finding's original files under `orig` (a hunk the plan did not list; found by a red-team read), `proven_fix(..., record)` splits `left` (only `{TESTS}` takes the ruled path) and runs the one-file check and the record check after the row and red-run checks and before the reader's verdict, `close(..., record)` refuses `--record` on a non-fix close, `cmd_close` passes `args.record`. `goal.py`: ONE added argument, `("--record", {"default": ""})`, on the `finding-close` line, which 2c and 2d also edit. `dev/toy/test-ruled-test-close.py` (new), row `ruled-test-close` and its relevel entry, one sentence in the delivery SKILL.md, and the restamped format blocks.

**Done line 1 is PARTIAL: o-records refused pending the owner's line form (owner item 194).** The owner-words half is not built: an `oNNNN` record is refused with "pending owner item 194". Done lines 2 to 5 are met as written.

**Evidence.** The toy passes (64 PASS lines) and fails on the base `outcomes.py` and `goal.py`; `regression.py red ruled-test-close` printed SEEN RED with this goal's diff reverse-applied. The one-review findings toy passes. The qa lane ran the 11 local rows (11/11) and `dev/package.py --static` passes. The 779 other rows and the GitHub run wait for the PR recheck.

**Reads, truthfully.** Plan sha 42636dbad: plan-review CEO, engineering and test design, all OK; red-team A and B found 7 breaks (principle 2 six, principle 8 one), recorded with `notify.py plan-record`. Owner record o1231 accepted principle 8 as it stands; principle 2 was REFUSED by the tool ("names a safety class... fix it in the build"), so its fix went into the build. The breaks, all fixed with a toy case: a `--files` addition carrying a second loosened test; the console "rests on" field supplying the names; a keyword negation list that missed refusals (retired: console records now approve only by the exact token, owner C622); `findings()` losing the original files after a reopen; `--break` restoring whole files (the red run reverse-applies only this diff); a trailing full stop (now the file is a whole token, owner C623). The red-team on the built head f50a87805 found a directory pathspec in `--files` passing the token check; fixed by requiring each `--files` entry to be one existing file (a blob at HEAD, or at the merge base for a deleted test). The red-team on ff490d16e printed NO BREAKS and stated by name that no test was loosened or deleted. Review: two passes on 402a14f8b, both OK. Leak readers: two, both NONE.

**Disclosures.** The first plan record carried CHECK lines for steps that had not run (build-gate, full-test-run, leak-readers, safety-classes, review) and no VERDICT lines; it was re-recorded (TD3102). In that re-record a `PENDING` line made the one-review goal print "AUTO-APPROVED ... by the owner" and move to step build: that line is FALSE, no owner approved anything (TD3103). The trust boundary is as ruled: the who and records-file checks assume the closing process is the operation's, and a same-user process that can set env and write files is outside what they defend (A3 and A4 of the red-team); a plan or build approval naming the goal and file cannot be told from a close approval by text, so the token is the owner's ruling. `outcomes.py` is about 20004 of 20480 bytes (cap): about 476 bytes of room; #5998 and 2c also edit it, so re-run `dev/package.py --static` after merging main. This PR was not opened or pushed by the worker.
