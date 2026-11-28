# Plan: v110-codex-toy-flow

## Implementation plan

Files: dev/toy/test-codex.sh
Lines: about 18
Gates: none
Classes: none

### What exists (read at the branch head)
- dev/toy/test-codex.sh moves HOME to "$T/home" (line 32) and sources dev/toy/reap.sh, which sets LOOP_FLOW to a file in the toy's own folder. The go step (`goal.py new codex-toy --here ...`, commands(), line 64) reads LOOP_FLOW when it is set and ~/.workflow-loop/flow.json when it is not (flow.py:84-96, goal.py:204), and refuses with "no skill flow is set" when neither names idea, plan, review, qa and ship.
- In the toy's own environment the setup step writes the built-in flow to LOOP_FLOW (settings.fill_private), so the fake run's go step passes on main. An agent that does not inherit LOOP_FLOW, or whose sandbox blocks the write, reads the home file, which setup did not leave: that is where #5955's refusal comes from (a hypothesis from the code and the fake run; the live run itself is not repeated here).
- private_list() (line 44) prepares the practice home (the empty private-names list) and is called by adopted() and as_codex().

### Design
Add `ensure_flow()` to the toy: it writes `$HOME/.workflow-loop/flow.json` (the built-in flow: idea, plan, review, qa, ship) only when the home has none, and prints a NOTE line saying so, so a setup that does write the home file shows no NOTE. In the toy's own environment (LOOP_FLOW set by reap.sh, setup writes there) the home is always empty after setup, so the NOTE prints in every adopted() call there; the no-NOTE case is a setup that writes the home file, which happens when LOOP_FLOW is unset. It is called (1) at the end of adopted(), after setup ran, and (2) in as_codex() before Codex starts (setup then runs inside the sandbox, where its write is not checked here, so the NOTE prints). private_list(), commands(), the prompt and every assertion are unchanged; FAKE_CHECKS stays 22 (no check is added; the NOTE is a printed line, not a check). The file lives only in the toy's temp HOME. Second part (ASK 116, the owner's ruling (a)): in as_codex() only, the Codex session is started with LOOP_FLOW set to the home file (`LOOP_FLOW="$HOME/.workflow-loop/flow.json"`), my option a1, not unsetting it (a2). Why: reap.sh sets LOOP_FLOW to a temp folder outside the sandbox's writable roots (the home flow folder is inside them), so a sandboxed setup that inherits it cannot write the flow and go refuses (#5955); pointing it at the home file lets setup write where it can and go read the same file, and it is explicit and visible in the toy (a2 would rely on the default path). reap.sh is not edited (other toys share it). The same run appends a diagnostic block to Codex's log before the kept copy is made: HOME and the LOOP_FLOW path (paths only, no other env value), the home file's size after the run, go's exit code and its first five output lines; the kept log (KEEP, outside the repo) is screened line by line by the runner's own helper. No other file changes (done line 3).

### What this goal shows, and what it does not (breaks 1 and 2 of the plan record)
- Shown, with no live Codex: the toy's go step is accepted when the home holds the flow (done line 1), and the toy's non-live cases are unchanged (done line 2's first half).
- NOT shown: the live outcome. The claim is "go step accepted in the toy; the live outcome unproven", not "codex-key-commands can pass".
- Done line 2's proof ("the live part exits 77 with codex absent") is CI's root run on the PR's GitHub run at the exact head: as root the toy skips the `home` part, so the two reds seen on a normal-user Mac run do not occur. On this Mac the toy exits 1 on `home` and `collide`, which the unchanged file also gives. Those two reds are filed separately as #5957 (home, collide) and #5958 (the setup write issue); no follow-up goal is created now. If CI does not run the row, or home or collide FAIL there, it comes back to top: no waiver.
- Done lines 1 and 2 are shown WITHOUT live Codex. The single live run (owner o1164) is the owner's exception for the record gate's row (codex-key-commands), not a proof this goal depends on; if the ledger, the tool or a reader will not take that reading, it is a re-freeze, which is the owner's.

### Tests and proof (codex off PATH everywhere; the live part is never run with codex on PATH)
1. Red first on main (the old file), with LOOP_FLOW UNSET (the go step reads LOOP_FLOW first and never the home file when it is set, so the proof must unset it): an adopted toy repo whose HOME has only the empty private-names file: the go line prints "REFUSED: no skill flow is set" (rc 1). Then, with the changed toy's ensure_flow() in a scratch run, both ways: (a) LOOP_FLOW unset and setup's own write works -> flow.json exists in the home and NO NOTE; (b) setup's own write is blocked (LOOP_FLOW in a read-only folder for setup) -> the NOTE prints and flow.json exists. (Pasted in the build report.)
2. With codex absent from PATH, `bash dev/toy/test-codex.sh`: every PASS and FAIL line is identical to the old file's run (33 PASS; the same two reds on this Mac; the live part SKIPPED with CODEX-E01), plus NOTE lines.
3. `git diff main...` lists dev/toy/test-codex.sh only (plus the goal's own files and the tool's record and generated-table commits).

### Known limits
- The case of an agent that inherits LOOP_FLOW is now covered for the Codex session by the second part (LOOP_FLOW points at the home file). Not covered: LOOP_HEALTH, LOOP_LANES_DIR and LOOP_SCHEDULE_HOME also point outside the writable roots, so the sandboxed health and regression commands may still hit a permission error (a separate matter, not in the done lines).
- Unproven here: that the live run then passes (it needs the agent to read the home file, and the sandbox's HOME to be the toy's HOME). A live rerun is the owner's exception (o1164), after the merge, with KEEP set to a file outside the repo and scanned before it is read.
- NOTE prints in the as_codex path always (setup has not run yet there) and, in the toy's own environment (LOOP_FLOW set), in every adopted() call; it is absent only when LOOP_FLOW is unset and setup writes the home file.
