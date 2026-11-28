# Plan: v110-codex-toy-flow

## Implementation plan

Files: dev/toy/test-codex.sh
Lines: about 3
Gates: none
Classes: none

### What exists (read at the branch head)
- dev/toy/test-codex.sh moves HOME to "$T/home" (line 32). `private_list()` (line 44) prepares that practice home: it makes `$HOME/.workflow-loop` and writes an empty `private-names` file. It is called by `adopted()` (line 55) and by `as_codex()` (line 104), so every repo the toy builds has a prepared home first.
- The go command (line 64) is `LOOP_ROLE=worker python3 .../goal.py new codex-toy --here ...`. goal.py reads `~/.workflow-loop/flow.json` (flow.py:84-96) and refuses with "REFUSED: no skill flow is set" unless idea, plan, review, qa and ship each name a skill. The toy's HOME has no such file, so the live run's go step is refused (#5955).
- Eight toys already prepare a flow the same way; the smallest is test-builtin-watch.sh:9, which writes `{'suite': {step: 'built-in' ...}, 'steps': {}}`.

### Design
In `private_list()`, after the private-names file, write `$HOME/.workflow-loop/flow.json` naming "built-in" for idea, plan, review, qa and ship (one python3 -c line, the form test-builtin-watch.sh uses). The file lives only in the toy's temp HOME. The commands, the prompt and the codex run are unchanged, so the codex run and the stand-in run still run the same lines. No other file changes (done line 3).

### Tests and proof (no Codex on PATH anywhere; the live part is never run with codex on PATH)
1. Red first on main (ab24021ef): the toy's own setup step already writes a built-in flow.json into the toy HOME when it can (settings.fill_private), so the fake run passes on main; the refusal shows only when that file is absent at the go step (a failed private write, as in #5955). So: in a scratch dir with HOME set to an empty scratch home, build the repo with make.sh (no setup), run the go line exactly as the toy's commands() prints it (`LOOP_ROLE=worker python3 .../goal.py new codex-toy --here --goal ... --done ...`); it prints "REFUSED: no skill flow is set" and exits 1. No Codex is involved.
2. After the change: the same scratch run, with its HOME prepared by the toy's private_list() (sourced from the changed toy), accepts the go line (goal.py new codex-toy is created, exit 0).
3. Done line 2: with codex off PATH, `bash dev/toy/test-codex.sh` ends with its non-live cases passing as before and the live part exiting 77 (SKIPPED). The 22 fake checks count (FAKE_CHECKS) is unchanged.
4. Done line 3: `git diff main...` lists dev/toy/test-codex.sh only (plus the goal's own files and the tool's record and generated-table commits).

### Known limits
- Assumption, unproven here: under Codex's sandbox the setup step's own write of flow.json fails (setup prints PRIVATE_NOT_WRITTEN and exits 0), which is why the go step is refused live; a flow.json put there before Codex starts is read by go if the sandbox's HOME is the toy's HOME. Whether the live run then passes is not shown by this goal.
- The live part itself (Codex on PATH) is not run to prove this goal (done line 2); whether codex-key-commands then passes live is the console-package run's business.
- No row, page or skill changes; the rows file is untouched.
