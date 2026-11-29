# Fix #5955 (merge blocker, no task; owner o1159): dev/toy/test-codex.sh's live part gives the toy HOME no flow.json, so its go step refuses ('no skill flow is set', flow.py:95) and codex-key-commands cannot pass live; the fix gives the toy HOME a flow.json or runs go with the built-in flow.

- Slug: v110-codex-toy-flow
- Review: one
- Touches: dev/toy/test-codex.sh, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-runs.tsv
- ETA: 265 active minutes (estimate 210m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. test-codex.sh's live part gives its toy HOME a flow.json, or runs go with the built-in flow, so `goal.py new codex-toy --here ...` no longer refuses with 'no skill flow is set'; shown failing first on main ab24021ef through a run of the toy's go step with no Codex, then passing.
2. Given Codex is not on PATH, the toy's non-live cases pass as before and the live part still exits 77 (SKIPPED); no live Codex is used to prove this goal.
3. No other toy, row, skill or page changes; the diff against main is dev/toy/test-codex.sh only, plus the goal's own files and the tool's record and generated-table commits.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes
- Title/claim: the toy's go step is accepted in the toy when LOOP_FLOW is unset and the home holds the flow (the toy's own run uses LOOP_FLOW, not the home file); the live outcome is unproven (#5955). It does NOT claim codex-key-commands can pass.
- Change: dev/toy/test-codex.sh only. New ensure_flow(): writes $HOME/.workflow-loop/flow.json (built-in for idea, plan, review, qa, ship) only when the home has none, and prints a NOTE line when it had to, so a setup that does write the home file shows no NOTE (in the toy's own environment setup writes to LOOP_FLOW, so the NOTE prints there; the no-NOTE case is LOOP_FLOW unset). Called at the end of adopted() and in as_codex() before Codex starts. private_list(), commands(), the prompt and every assertion are unchanged; FAKE_CHECKS stays 22 (no check added).
- Why: the toy's environment sets LOOP_FLOW (reap.sh) and its setup writes the flow there, so the fake run's go step passes on main; an agent that does not inherit LOOP_FLOW, or whose sandbox blocks setup's write, reads the home file, which setup did not leave (hypothesis from the code; the live run is not repeated here).
- LOOP_FLOW (owner ruling (a), ASK 116): as_codex() starts the Codex session with LOOP_FLOW set to the home file (option a1; unsetting it, a2, was the alternative; a1 is explicit). reap.sh is not edited. Not covered: LOOP_HEALTH, LOOP_LANES_DIR, LOOP_SCHEDULE_HOME also point outside the sandbox's writable roots, so the sandboxed health and regression commands may still hit a permission error (separate, not in the done lines).
- Diagnostic for the single live run (o1164): the toy appends to Codex's log a DIAG block (HOME, the LOOP_FLOW path, the home file's size, go's exit code and first output lines); the kept log (KEEP outside the repo) is screened and scanned before anyone reads it.
- Red first, LOOP_FLOW path (codex off PATH, scratch repo): the Codex session inherits LOOP_FLOW pointing at a file setup cannot write: setup prints PRIVATE_NOT_WRITTEN (Permission denied), go prints "REFUSED: no skill flow is set" (rc 1); with LOOP_FLOW at the home file: setup writes it, go prints "FROZEN codex-toy ... step=idea" (rc 0).
- Red first, ensure_flow (codex off PATH, scratch repo, LOOP_FLOW unset): the old code, HOME with only the empty private-names file: "REFUSED: no skill flow is set" (rc 1). New ensure_flow, both ways: setup's own write works -> flow.json in the home, no NOTE; setup's write blocked -> the NOTE prints and flow.json exists.
- Toy run, codex off PATH: every PASS/FAIL line identical to the old file's run (33 PASS, the same 2 FAIL on this Mac: home, collide), the live part SKIPPED (CODEX-E01), plus NOTE lines (one per adopted() call in the toy's own environment, and one per Codex run).
- Done line 2 is proven only on the PR's GitHub run at the exact head, with codex absent (CI runs as root, so `home` is skipped): the toy's non-live cases pass and the live part exits 77. On this Mac the toy exits 1 on two reds (home, collide) that main also has (#5957; the setup write issue is #5958). If CI does not run the row, or if home or collide FAIL there, it comes back to top: no waiver. No follow-up goal now.
- Done lines 1 and 2 are shown WITHOUT live Codex. The single live run (owner o1164) is the owner's exception for the record gate's row (codex-key-commands); a live rerun for this goal needs the owner's word again, with KEEP set to a file outside the repo and scanned before it is read.
- The `unset ... LOOP_FLOW` at test-codex.sh:16 is a no-op: it runs before reap.sh is sourced (line 18), which then sets LOOP_FLOW (reap.sh:53). It is LEFT as it is: removing or moving it would widen the change beyond the done lines, and the new as_codex() line sets LOOP_FLOW itself for the Codex session.
- The sandbox risk for LOOP_HEALTH, LOOP_LANES_DIR and LOOP_SCHEDULE_HOME (they also point outside the writable roots) is filed as https://github.com/Charlie-org146/agent-workflow-template/issues/5959 (it names the 08:29-08:30 live log's two PASS lines, health and regression run); not fixed in this goal.
- LIMIT OF THE PROOF (review note 5): ensure_flow() writes the home file before Codex starts, so a passing go shows that go no longer refuses (done line 1) but NOT that setup's own write works under the sandbox; the DIAG block in the kept log of the single live run says which flow file go read and what go printed.
- QA record, AUTO-APPROVED line (accepted by top, TD2801): "the live run of codex-key-commands (owner o1164) is the one row not run here; whether done line 2's live part exits 77 is shown on the PR's GitHub run (CI root run), not on this Mac." Together with the plan's Break 1 line (done line 2's proof = CI's ROOT run, with `home` skipped as root, #5957 and #5958) it moves nothing the plan had recorded, and done line 2's wording is unchanged.
- QA record, what the two CHECK lines rest on: safety-classes 1 rests on my own read of the 3 changed files (a toy script, the plan, the goal file), not a tool scan; build-gate 1 rests on `bash -n dev/toy/test-codex.sh` at each commit (there is no other build).
- owner 113 (C365): ls-narrow-triggers shard 30 to 45, that one assertion in dev/toy/test-local-schedule.sh; o755's 30 was reset by goal 0's C345 limit.
- term 19 follows QUICK-5 (o1174, #5965): the first check of the same toy now expects main's generated runner lines exactly (`IDS=$(... regression.py ids --but-skips) || exit 1  # QUICK-5: ...` and `R="... regression.py run --ids $IDS"`, whole-line, `grep -qxF`) in place of the old `run nightly --reuse --tier goal`.
