# Task 24 goal 1 (owner approved C550; page task-24-session-token-budget-DRAFT-2026-11-29.md sha256 e6ccff207ad21fd54ef474d1c1beae0a5c8d3b6653032fbd75cd1006c599c025): the per-session token reading.

- Slug: v110-session-budget-read
- Review: one
- Touches: .loop/regression.tsv, skills/workflow-monitoring/scripts, dev/toy, .loop/regression-relevel.tsv
- ETA: 300 active minutes (estimate 238m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given a running session, when the 15-minute reader runs, then its model, effort, context size and tokens since the last reading are saved, with the source of each figure named (report or estimate).
2. Given the reader runs, then it starts no model call (BDGT-4), and a toy shows it is a script.
3. Given a platform with no per-session token report, then the figure is marked estimate, never shown as measured.
4. The package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes

What this adds: `skills/workflow-monitoring/scripts/session_reading.py`, a plain script (no model call, no network) that reads each session's own transcript usage lines and appends one JSON line per file per reading to `<home>/session-readings.jsonl`: model, effort, context size and tokens since the last reading, each with a source (`report`, `estimate` or `none`). A transcript with no usage lines is marked `estimate` with null figures and carries the account's `weekly_pct` and `weekly_reset` with `weekly_source: "caller"` and `weekly_scope: "account"`. Subagent transcripts are rows of `kind: "subagent"` naming their `parent`. Toy: `dev/toy/test-session-reading.py` (33 checks). One regression row and its level entry.

Real-transcript smoke, counts only: over a 30-minute window on one machine, 56 rows (13 session rows, 43 subagent rows), every figure source `report`; a first reading marks `first: true` and counts a file's whole history; the second reading, 56 rows with `first: false`, held 79,644 tokens.

Order, as it happened: the plan (13d50231a), then the first build (57ea59e8d) before any counted read, then plan edits and hardening (793f160c8). Read rounds B and C were void (the plan text changed under them). Round D (plan dcc4174d0712) and round F (plan 74e233ad0d3e) are the counted rounds, plus one confirming read at 59ea9c7f8 ("VERDICT: no break"). The plan text is stale against the code (it says 28 toy checks, head 6e9630573 and Lines 359; the toy has 33 checks and the real diff is 378 lines).

Breaks and fixes:
- Round D, principle 2 (two breaks; the tool accepted them itself on `step build` with an empty reason, under one-review): "null model and zero context as source report when every usage line is sidechain" and "state read before the lock". Both fixed in caf659f1e and covered by the sidechain-only and lock toy cases. Superseded by the fixed and read code.
- Round F, principles 6, 7, 4: raw file name in the state file, `fchmod` on Windows, a bypassable process-start ban. Fixed in 75eda27e3 with toy cases.
- Principle 2 (weekly figures with no source or scope): fixed in 59ea9c7f8. The owner's "accept v110-session-budget-read breaks principles 2" (o1230) was refused by plan-accept: "a break of principle 2 names a safety class, and on a one-review goal none is accepted. Fix: fix it in the build or drop that part (ONE_REVIEW_SAFETY_BREAK)". The break is fixed in the build, and the confirming read recorded NO BREAKS.
- Four critical findings from the adversarial reader (a list-typed request id, a deeply nested first line, a named pipe, crash order) fixed in 00d112afe.

Known and left (later items): the 15-minute timer is not wired (a script, not a model run); Codex sessions are not listed, so done line 3 holds for a Claude transcript with no usage lines only; `tokens` includes cache reads; consumers must skip `first` rows and not sum the account-wide weekly figures; rows with no new tokens are still written; no pruning or rotation; each run re-reads every transcript; a lost state file counts history again; a rewrite that ends longer than the saved total is not seen; only the first line per request is kept (about 3000 real duplicates were identical).

Checks: qa lane 9 passed, 2 known reds not from this change (ls-size-budget, ls-judge-login), 0 failed. `dev/toy/test-package-tracked.py` fails one line, "head: … (4 files, 1 failures)", in worktree checkouts before and after these files; the same row passes inside the lane. The merge waits for #5999.

- C659 (APPROVES v110-session-budget-read dev/toy/test-session-reading.py): the toy now sets USERPROFILE beside HOME in its isolated environment, so `dev/toy/test-home-guard.py isolate` passes (it named this toy before). One line changed; the toy still passes all checks.
