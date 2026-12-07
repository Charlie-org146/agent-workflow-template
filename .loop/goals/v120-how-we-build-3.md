# How we build, part 3: each step declares what it reads, and a trace of what it read proves the declaration (v1.2.0, #6077, brief item e6)

- Slug: v120-how-we-build-3
- Review: one
- Touches: skills/workflow-delivery/scripts/reads.py, skills/workflow-delivery/scripts/goal_steps.py, skills/workflow-monitoring/scripts/notify.py, skills/workflow-monitoring/scripts/govern_hook.py, skills/workflow-regression/scripts/lanes_cli.py, dev/toy, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv
- ETA: 370 active minutes (estimate 294m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a plan file whose step has no `Reads:` line, when the plan gate runs (`notify.py plan-record`), then the plan is refused with a named code (READS_MISSING) and the fix line; a plan whose every step has one passes this check.
2. Given a step whose recorded trace shows a read of a file its `Reads:` line does not cover, when the step is closed, then the close is refused with READS_UNDECLARED naming the file; a toy step that reads an undeclared file fails the gate.
3. Given a step whose `Reads:` line lists more than its trace shows it read, when the trace is recorded, then the declaration is narrowed to what was read and the narrowing is listed (READS_NARROWED, each removed path named); a toy step that declares two files and reads one ends with one. The narrowing never adds a path.
4. Given the trace reader, then it records only paths inside the repo and its own step folder, never file contents, and a trace holding any path outside them is refused before it is written.
5. Given the package, then every script stays under 20,480 bytes and none newly crosses 19,000, new files stay within MAX_FILES, no test is loosened, no existing row turns red, and committed text names no private value, path or session.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
