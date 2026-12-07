# How we build, part 3: each step declares what it reads, and a trace of what it read proves the declaration (v1.2.0, #6077, brief item e6)

- Slug: v120-how-we-build-3
- Review: one
- Touches: skills/workflow-delivery/scripts/reads.py, skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-monitoring/scripts/notify.py, skills/workflow-monitoring/scripts/govern_hook.py, skills/workflow-regression/scripts/lanes_cli.py, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv
- ETA: 370 active minutes (estimate 294m plus a 25% margin)
- Order: builds after G4-2 (the goal that changes the plan gate) has merged. G5 (v120-how-we-build-2, #6117) is already merged. Until G4-2 merges this goal touches none of its files.

## Searched (the owner's rule 5), as read for this draft

- In this repo (read on origin/main): `lanes_cli.py check` already validates each row's `# reads:` declarations (rows only, not steps). `reads.py` records and gates a reviewer's `READ:` line. The plan gate is `notify.py plan-review` and `plan-record`, with the refusal in `guards.py` (the "no try used" text, PLAN_BREAK). `goal_steps.py` syncs the Touches line at `step`.
- On origin: `loop/v110-fast-reads` (goal and plan files only; its done lines are about narrowing which rows a change selects, not about steps) and `loop/v110-fast-reads-decl` (declaration repairs to test headers; already carried by v120-how-we-build-2, so nothing here repeats it). Neither holds a trace reader.
- `loop/v110-fast-reads-trace`: on the Mac only, at 02b96c16, goal and plan files only and no code (its plan file was read for this draft). It is about regression ROWS (its subject is how `lanes-trace` is sliced across shards and how row headers are proved), not about plan steps. Prior art for the trace's cost: one serial trace of the land rows measured over 2,400 s on the Mac, so a trace of a whole tree is slow and any step trace here is per step, not per row set.
- `loop/v110-fast-reads-static` (8c1f7e0c, Mac only): repairs the land rows' `# reads:` headers by a static scan so a change selects only the rows it reaches (21 files, +76/-18, mostly `dev/toy` header lines). It is about rows, not steps, so it is prior art only and gives this goal nothing to reuse.
- Main already has a portable read tracer, `dev/toy/check-reads.sh`. It runs a command with a Python audit hook (a sitecustomize on PYTHONPATH logging the events open, cpython.run_file, os.listdir, os.scandir and glob.glob) and a python3 shim first on PATH that logs every launch; a launch the hook never saw is a named failure (LANES-TRACE-NOHOOK). Rows `lanes-trace`, `lanes-trace-check`, `lanes-trace-hook-173`, `lanes-trace-nightly` and `lanes-headers` use it. Its limits as read from its header: it logs Python reads only (bash reads are covered by a static scan), it keeps only skill files under the traced repo's `skills/` plus hashes of copies outside it, and it is written for rows, not steps. This draft's first version said no tool fits; that was wrong, this one fits in part.
- Outside: Bazel-style declared inputs (adopted as the idea: a step names its inputs, an undeclared read is a defect); `strace` (Linux) and `fs_usage` (macOS) for the trace. Neither runs on the owner's Windows PC and neither is a dependency we may add; see "Trace source" below.

## Adopts

- Declared inputs: the Bazel idea, not the tool. A step's plan carries one `Reads:` line listing paths or directories, checked at the plan gate in the same place as e2's read count.
- The trace: adopt what exists first. `dev/toy/check-reads.sh` (see Searched) already traces Python reads portably; the plan step 1 decides how much of it a step trace reuses. A new small reader is built only for what it does not cover (reads by a step that are not Python, reads outside `skills/`), with that stated reason.

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a plan file whose step has no `Reads:` line, when the plan gate runs (`notify.py plan-record`), then the plan is refused with a named code (READS_MISSING) and the fix line; a plan whose every step has one passes this check.
2. Given a step whose recorded trace shows a read of a file its `Reads:` line does not cover, when the step is closed, then the close is refused with READS_UNDECLARED naming the file; a toy step that reads an undeclared file fails the gate.
3. Given a step whose `Reads:` line lists more than its trace shows it read, when the trace is recorded, then the declaration is narrowed to what was read and the narrowing is listed (READS_NARROWED, each removed path named); a toy step that declares two files and reads one ends with one. The narrowing never adds a path.
4. Given the trace reader, then it records only paths inside the repo and its own step folder, never file contents, and a trace holding any path outside them is refused before it is written.
5. Given the package, then every script stays under 20,480 bytes and none newly crosses 19,000, new files stay within MAX_FILES, no test is loosened, no existing row turns red, and committed text names no private value, path or session.

## Trace source (the open question the worker settles at plan time)

The trace must come from what the step actually opened. Four candidates, each to be priced in the plan before one is chosen:

- D: reuse the audit-hook tracer already on main, `dev/toy/check-reads.sh` (its hook and python3 shim), pointed at a step instead of a row. It sees every Python open, listdir, scandir and glob in the step, not only the loop's helpers, and it is portable. Limits to price: Python reads only (a worker's shell reads are not seen), and today it keeps only files under `skills/`, so reads elsewhere (for example `dev/toy`, `.loop`) need its filter widened; it is a toy script with size and no-reword constraints from its own toys. Leaning: D leads, with A as the fallback for what D does not see.
- A: the Python and git calls the loop scripts make, wrapped so each read is logged by the script itself (a log of opens in the loop's own helpers). Portable on every machine; it sees only reads made through those helpers, so a read by a worker's own shell is not seen. The fallback for what D does not see; the limit is stated in the plan and in the PR notes.
- B: `strace` or `fs_usage`. Sees everything; not available on the owner's Windows PC, and not a dependency to add. Rejected unless the plan shows a portable path.
- C: the reviewer's `READ:` lines (already recorded by reads.py) as the trace of last resort. Weak: a person's claim, not a measurement. Allowed only as a fallback marked "claimed" and never as proof for done line 2.

Whichever is chosen, done line 2 proves undeclared reads only for what that source sees (D: Python reads; A: reads through the loop's helpers). The goal file and the PR notes state that limit, so no one reads "proved" as "complete". No docs page carries it (how-to docs wait for template 2.0).

## In this goal
- The `Reads:` line in the plan format; the READS_MISSING check at `plan-record`.
- The trace reader (a new small script, or inside reads.py if the size rules allow; a new file under skills/ only if the release gate allows it) and the two refusals and the narrowing above.
- One toy per refusal and one for the narrowing; one row each, seen red on GitHub first.

## Not in this goal
- Rules 1 to 5 of the owner (v120-how-we-build-1 and -2 own them); the row-selection narrowing of `loop/v110-fast-reads`; any edit to existing rows' `# reads:` headers beyond what the toys need; Codex, mend.py, any local test lane.

## Who keeps this today, the tool, the slip refused

| Item | Kept today by | Enforced by (this goal) | Test, seen RED first |
|---|---|---|---|
| Step declares reads | `lanes_cli.py check` for rows only; nothing for steps | `Reads:` line and READS_MISSING at the plan gate | a toy plan with a step and no `Reads:` is refused; with one it passes |
| Declared covers read | the reviewer by habit | trace compared to the declaration at close (READS_UNDECLARED) | a toy step reads an undeclared file: the close is refused |
| Declared is not wider than read | nothing | the narrowing (READS_NARROWED) | a toy step declares two, reads one: one remains, the removed path is listed |

Each test row is seen red on GitHub (one dispatch at a red head holding the toys and rows without the tool, then one at the fix head, each on the console's word), never locally.

## Plan (sketch; the worker's plan file refines it)
1. Search again online and record the result; read `dev/toy/check-reads.sh` and the `-trace` plan file (read only); choose the trace source (D, A, B or C above) with its cost in the plan.
2. The `Reads:` line and READS_MISSING, with the plan gate toy.
3. The trace reader and done lines 2 and 4, with the toys.
4. The narrowing (done line 3), with its toy.
5. Size and privacy check last. No docs step (how-to docs wait for template 2.0).

## Rules every step keeps
- The owner's rule 1 (a defect row names its issue) and rule 2 (a row that checks printed lines also requires exit status 0, captured first).
- Every Touches line is in the committed goal file before the first push.
- Nothing runs locally; proof is GitHub's checks at the exact head and the two dispatches above.
- No private names, paths, emails or secrets in committed text; `private.py scan` is clean before any PR text.

## Gap notes (what this draft did not check)
- The plan-gate code was located (notify.py, govern_hook.py `plan_record`, guards.py) but not read in full; the Touches line and the `Reads:` check point are the draft's best reading and the worker confirms them at step 1.
- The `-trace` branch's plan file was read (via a copy, not the branch); it holds no code. `loop/v110-fast-reads-static` was not read by this draft; its description comes from the console's read of its diffstat and goal text. The `-decl` branch was read only by its diffstat and goal text; G5 already carries it.
- `dev/toy/check-reads.sh` was read as far as the first 60 lines (its header, the hook and the run script); the shim, the verdict logic and its toys were not read. Its limits above come from its header comment.
- The ETA is an estimate from #6077's figure, not a measurement; if option D is kept it may fall, since the hook exists.
- This draft's step-level `Reads:` line has no precedent in the code: `check-reads.sh` and `# reads:` headers are for rows. The worker confirms at step 1 that a step can be traced by the same hook.
- If G4-2 is late, this goal waits and, in v1.2.0's fixed-time scope, moves out first.
- draft estimated 270; the plan step re-measures

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
