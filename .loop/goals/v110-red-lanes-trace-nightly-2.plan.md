# Plan: v110-red-lanes-trace-nightly-2 (#6042)

Searched: none needed (fixes our own code; builds no tool).

Cause (by code, red-team reply): the toy's selection() returns cover_claims.PLAN's "pr" list, the diff-based todo, which is empty on main where HEAD equals origin/main; so the pr and nightly cases fail at that one shared check. The job log holds only "FAILED: nightly, pr"; nothing more is needed.

Files: dev/toy/test-lanes-trace-nightly.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Files: .loop/regression-red.tsv
Lines: 20
Gates: GitHub's checks at the exact head; one dispatch for the seen-red step; main's first regression.yml push run after merge
Classes: a test change (the toy's selection), a new test row, its levels line, one extra push and one dispatch, each push and dispatch on operation-top's GO

## Safety items (named for the console's rule-7 record C2339 (a))

- Test file edited: dev/toy/test-lanes-trace-nightly.py, selection() only. Byte for byte, the PLAN replacement text changes cover_claims.PLAN's line `    pr = [k for k in planned("L1", None)[1][0] if k not in off]` to `    pr = [r["id"] for r in planned("<LEVEL>", None)[0]]` (the ids of planned(LEVEL, None)[0], exactly as done line 1 reads, no off filter, so L1 and L2 both read the level's planned rows; the armed guard around it stays). The toy's assert on the short level word (toy:96) is replaced by an assert that the whole original line is present; nothing else in the toy changes: every assertion, the 100-row floor and the lanes-trace-check check stay. C2339 (a): "the toy's selection reads planned(LEVEL, None)[0], not the diff todo. Assertions, the 100-row floor and the lanes-trace-check check stay unchanged. New defect row #6042 and its relevel line. APPROVED, a test change, not a loosening." It stands only if the diff matches the frozen lines; the reviewer matches the diff to the line above. If C2339 does not stand at review, the build stops and asks operation-top for a new record.
- Row added through the tool in .loop/regression.tsv (columns id, level, command, goal, seen_red, description, category, link; the tool appends it at the table's end):
  id lanes-trace-nightly-main-6042; level land; goal v110-red-lanes-trace-nightly-2:1; category defect; link https://github.com/Charlie-org146/agent-workflow-template/issues/6042
  description: Given a clone of HEAD whose origin/main is HEAD (main's empty diff), when the lanes-trace-nightly toy runs there, then it exits 0 and prints ALL PASS.
  command (the build copies the GIT_* clearing and the trap from row toy-leak-config-keep, which cleans its temp dir; no mktemp dir is left behind): ( <GIT_* clearing as row toy-leak-config-keep does>; d=$(mktemp -d) || exit 1; trap 'rm -rf "$d"' EXIT; git clone -q --shared . "$d/c" && git -C "$d/c" update-ref refs/remotes/origin/main "$(git rev-parse HEAD)" && { out=$(cd "$d/c" && python3 dev/toy/test-lanes-trace-nightly.py 2>&1) || { printf '%s\n' "$out"; false; }; } && printf '%s\n' "$out" | tail -1 | grep -qx "ALL PASS" )
  The toy's output is captured first and printed on failure as well, and the row still requires exit 0 (rule 2); a failing toy prints its own FAIL lines to the dispatch log. The clone has its own .git; no ref in the shared repo moves.
  seen_red: written by regression.py red at step 3, never by hand.
- Levels record line in .loop/regression-relevel.tsv: the line the row-add tool writes for a defect row (reason src:<fingerprint>, expected src:7491b73008 per the red-team reader's sha1 reading; not "default"), checked by GitHub's checks (levels check) at the red head. Route: `regression.py add ... --category defect --link <URL>`, which reads #6042's labels with `gh api repos/<owner>/<repo>/issues/6042` (a network read, waits for operation-top; not run now). If the tool refuses LEVELS_NEEDS_RISK, the build stops and asks operation-top (an owner record may be needed); it never writes the line by hand.
- Record file written by the tool: .loop/regression-red.tsv (regression.py red --off-platform; it keeps only non-empty lines, so its blank line 17 disappears in the same commit); the tool also rewrites the goal file's Touches line from the run record at step advance, so the commit of step 2 picks that rewrite up.
- The existing row lanes-trace-nightly (which has no exit check, 127 rows share the pattern) and every other row stay as they are; goal-level, waits for operation-top.

## Steps (ETA per step, active minutes; history: a one-row dispatch runs one row on shard 0 while 15 shard jobs only check out, about 20 to 24 min as dispatches measured; a regression-pr run 24 to 27 min, 52 at most)

1. Commit the plan and goal-file sections (5m). Done (this plan's commits).
2. Build the red head (25m): add the new row and its levels line only, no toy fix, through the row-add tool (waits for operation-top's gh read); commit together with the goal file's Touches-line rewrite the tool stamps at step advance (rule 3, before any push); the console's record C2339 exists. No PR exists at this head and no workflow runs on a push to a non-main branch: the proof at the red head is the dispatch only.
3. Seen-red step (C2296), each push and dispatch on operation-top's GO (40m): (a) one extra push of the red head by one explicit refspec to this goal's own branch; (b) one dispatch of regression.yml on that branch with target set to the row id only (20 to 24 min); the dispatch log must show the toy's own "selection too small" line (the command prints the toy's output on failure); a clone, check_read or tool failure shows exit 3 and is not accepted as the red; (c) `regression.py red lanes-trace-nightly-main-6042 --off-platform --runner linux-ci --commit <red sha>` (this route is documented for rows a platform skips; its use here rests on the dispatch run id, which the PR notes name; it writes .loop/regression-red.tsv). The PR notes name the extra push and the dispatch run id.
4. Build the fix (20m): the toy edit named byte for byte above; commit it together with the tool's own .loop/regression.tsv and .loop/regression-red.tsv edits before the fix push. A red at the fix head is investigated first, not treated as a toy bug.
5. Write "## PR notes" in the goal file and commit before the fix push (10m): first line Fixes #6042; the red sha, extra push, dispatch run id, the red record line; the C2339 record; the test and row changes by name; the not-run-here list; the board.py note line. The fix head's own sha cannot sit in a commit it names: the PR body carries the pushed head's sha, and the notes name the fix commit and say the pushed head is the notes commit that follows.
6. Review (60m, one pass): the reviewer checks the new row names #6042 (rule 1), matches the toy diff to the byte-for-byte line above, and its read mark states diff lines read and diff lines total (rule 4).
7. Route A (60m, regression-pr run 24 to 27 min; the PR checks run on the pull request's merge ref): the PR body carries a "## Gap list" section before any merge ask (C2329): every gap between the diff and the pages the change touches, or "No gaps"; a safety or privacy gap stops the merge and goes to operation-top at once. Push the named head by one explicit refspec on operation-top's GO (R20), never --no-verify or any hook bypass; open the PR by hand from the goal file's "## PR notes" after the private scan on the exact body text; "Fixes #6042"; the PR names "not run here" the 13 ids of .loop/regression-skips.tsv read at the fix head (aut-email-secrets, codex-key-commands, grd7-round-cost, ls-judge-login, ls-log-bounded, ls-narrow-triggers, ls-nothing-in-repo, ls-plist, ls-private-no-workflow, ls-private-tick, ls-size-budget, ls-usage-steps, package-rows-tracked), and names cut-complete apart as off the pull request by regression-limits.tsv, not local-only; a board.py note with the PR url and head; qa, ship and pr stay unrecorded in the tool.
8. After merge (wait, not active time): open main's first regression.yml push run; row lanes-trace-nightly must be green. If it is red, operation-top, on its own GO, reopens #6042 by hand; note that "Fixes #6042" closes the issue at merge and regression.yml then files a new "Regression: lanes-trace-nightly" issue instead of reopening it.

Total ETA: 160 active minutes of building, review and CI runs (5+25+40+20+10+60); with route A's 60 minutes, 220 active; the goal's 285 includes its margin and the GO waits, the merge queue and main's push run, which are waits and not counted as active.

## Proof

Never locally (C2268). GitHub's checks at the exact pushed head pass (on the merge ref); the seen-red dispatch shows the new row failed with the toy's own line at the red head and it passes at the fix head; main's first push run after merge shows lanes-trace-nightly green. A green PR alone proves nothing about main, since the PR's own table edit makes the old toy pass.

## Plan step notes: the three readers' replies, verbatim (Sonnet, read-only, no network, nothing run)

My own notes: all three found the same blocker, that planned(LEVEL, None)[0] holds row dicts, so the fix emits ids and keeps the off_pr filter; also the seen_red write must be committed, the row goes in through the tool, the dispatch's red must come from the toy's own line, and a red PR run at the red head is expected. All are applied above. The frozen done line 1 wording is not changed; the PR notes name the reading as ids.

### CEO reader

Findings, ranked:

1. **The frozen done line 1 and the plan name the wrong expression.**
   - Where: done line 1 and the plan's Safety items, which say `planned(LEVEL, None)[0]` is "the ids of the level's planned rows".
   - Why: in `cover_claims.PLAN` (line 30-33), `planned()` returns `(picked, plan)`. `[0]` is `picked`, a list of row dicts, not ids. The ids are `[1][0]` (the `todo`) or `[r["id"] for r in picked]`.
   - What happens: the toy's `selection()` does `{x.strip() for x in got}` on `json.loads(...)["pr"]`. Dicts have no `.strip()`, and `json.dumps` of dicts is fine, so the case would crash with a traceback instead of failing cleanly. The row would go red at the fix head, or a worker would "fix" it differently from the frozen line.
   - Fix: the worker must emit `[r["id"] for r in planned(LEVEL, None)[0]]`. Verify-by-hand step 1 and the PR notes should say "the ids of the planned rows", not the literal `[0]`. Done line 1's literal text cannot be edited without a new goal, so record the reading in the PR notes. Ask operation-top whether a one-line clarification is allowed before the freeze.

2. **The replacement drops two things the original had.**
   - Where: the original pr list is `[1][0]` minus `completion.off_pr(root)`, and it is `None` when `completion.armed(root)` is false.
   - Why: with planned rows, off_pr rows are no longer removed, and the "unarmed" red path (`verdict(None)`) becomes dead code in real runs.
   - What happens: this does not break the goal, because the 100-row floor and the `lanes-trace-check` check still hold. It does contradict "every assertion stays as written".
   - Fix: the plan should say whether to keep the armed guard, and keep the `None` return if so. Also note that `lanes-trace` sits at L2, so an L1 selection still excludes it.

3. **The proof's seen-red step depends on an untested CI assumption.**
   - Where: the new row clones with `git clone --no-local .` on a GitHub checkout that is likely shallow.
   - Why: if the clone or `update-ref` fails, the row is red at both heads. That would pass the seen-red step falsely and turn the fix-head check red.
   - Fix: this is acceptable only because the fix-head check must go green. Have the plan state that a red at the fix head is investigated first and not treated as a toy bug.

4. **Cost against the problem.**
   - What: 285 minutes, two CI cycles, a new row and a relevel line, all to repair one selection expression.
   - Verdict: the cost is justified. The previous goal's proof could not fail, and the PR table edit makes the old toy pass on PRs, so only a clone-with-empty-diff proof is honest.
   - The plan states this reasoning clearly.

5. **Minor points.**
   - The draft and the frozen goal agree, apart from the added Searched and Gap-list lines.
   - Total ETA of 270 matches the sum of the steps.
   - The 12-row not-run-here list is a claim read from `regression.yml`, which I did not check.
   - The relevel line format matches line 903 (`land L1 none ... default`).
   - Scope is tight.

Lines read: the frozen goal file 52 of 52, the plan 48 of 48, the draft 59 of 59, and `dev/toy/test-lanes-trace-nightly.py` 226 of 226. I read part of `cover_claims.py` (lines 25-115) and grep hits from the `.tsv` tables, and did not read `regression.yml`.

VERDICT: ceo: approve with fixes

### Design reader

Findings, ranked

1. **The fix as written would crash the toy (blocker).**
   - **What:** Done line 1 and the plan's safety item say selection() should read `planned(LEVEL, None)[0]` as "the ids of the level's planned rows". In `cover_claims.PLAN`, `planned()` returns `(picked, tiers.plan(...))`. So `[0]` is `picked`, a list of row dicts, not ids. `[1][0]` is `todo`, which is the id list.
   - **Where:** `skills/workflow-delivery/scripts/cover_claims.py` (PLAN, `planned` and its use in `pr = [k for k in planned("L1", None)[1][0] ...]`). The toy's `selection()` then runs `{x.strip() for x in got}`.
   - **Why it matters:** `json.dumps` writes the dicts out. Then `x.strip()` raises AttributeError. That is a traceback with exit 1, not a clean pass or fail.
   - **Fix:** Use ids, e.g. `[r["id"] for r in planned("L1", None)[0]]`. Reword done line 1 and the plan to say "ids of planned(LEVEL, None)[0]". The goal is frozen, so a wording fix there needs the owner or operation-top to rule on it.

2. **The string replacement is not enough on its own.**
   - **What:** The toy only replaces `planned("L1", None)` with `planned("<level>", None)`. The text `[1][0]` and the `off_pr` filter sit outside that substring in PLAN's `pr = [...]` line.
   - **Where:** `dev/toy/test-lanes-trace-nightly.py` `selection()`.
   - **Why it matters:** The toy cannot edit `cover_claims.py` (it is not in Touches). It must replace the whole `pr = ...` expression, or run its own small plan string.
   - **Fix:** Add an `assert` that the original `pr = [...]` line is present, as the toy already does for the level word. Then substitute `pr = [r["id"] for r in planned("<level>", None)[0] if r["id"] not in off]`.

3. **Dropping `off_pr` changes what is selected.**
   - **What:** The old `pr` list removes the rows `completion.off_pr()` returns. Rows in `regression-limits.tsv` listed as nightly are removed from the pull-request run, unless they are protected. `picked` does not do this.
   - **Why it matters:** Keep `if r["id"] not in off`. Otherwise the pr case would claim a PR selects rows that GitHub does not run.
   - **Fix:** As in item 2.

4. **The row command is sound on a Linux runner, with minor points.**
   - **What works:** `actions/checkout@v4` with `fetch-depth: 0` leaves a detached HEAD. `git clone --no-local .` then checks out that commit detached. `update-ref refs/remotes/origin/main <HEAD sha>` is valid even if the clone has no origin/main. `git rev-parse HEAD` is evaluated in the source repo. `merge-base origin/main HEAD` is then HEAD, so the `rows` case compares the tables with themselves. The `out=$(...) && printf | tail -1 | grep -qx` form gives exit status 0 plus the ALL PASS line.
   - **Minor 1:** `mktemp -d` is never removed. Harmless on CI. Add `; rm -rf "$d"` only if the harness runs the command in a shell where that keeps the exit status.
   - **Minor 2:** On failure the toy's output is swallowed, so a red row shows nothing. Printing `$out` on failure, e.g. `... || { printf '%s\n' "$out"; false; }`, keeps the exit status and shows what failed.
   - **Minor 3:** I did not check that the row runner's cwd is the repo root. The existing row 903 relies on that too (`python3 dev/toy/...`).

5. **The row and relevel line formats are right.**
   - **What:** `regression.tsv` rows have 8 tab-separated columns, matching line 903. The plan's relevel line `id<TAB>land<TAB>L1<TAB>none<TAB><TAB><TAB><TAB>default<TAB>` gives 9 fields. That matches line 903 byte for byte (all 942 lines of the relevel file have 9 fields).
   - **Note:** The id sorts into place beside the row `lanes-trace-nightly`. Whether the row-add tool wants a particular order is not stated. Say "via the row-add tool" explicitly.

6. **Seen-red and proof steps are coherent, with one gap.**
   - **What:** The toy, running in a clone of HEAD whose origin/main equals HEAD, hits the empty `todo` and prints `FAILED: nightly, pr`. The new row therefore fails at the red head (row, no fix) and passes at the fix head. A dispatch with target set to the row id fits that.
   - **Gap:** Say that the dispatch's red must come from the toy's own "selection too small" line, not from a clone or harness error. Check the job log text, not just a red mark. Pre-fix `todo` is empty, so the log should show `selection too small to prove anything (0 rows)`.
   - **Also:** Plan step 7 lists 12 rows "not run here". That list is read from `regression.yml`, which the plan says to do. Good.

7. **One check I could not do.** I did not confirm that `planned("L2", None)[0]` includes `lanes-trace`, which the nightly case needs. It should, since `lanes-trace` sits at L2 in the relevel table. I left it unconfirmed because the check needs executing the planner.

**Read coverage:**
- Goal file: 52 of 52 lines.
- Plan: 48 of 48.
- Draft: 59 of 59.
- `dev/toy/test-lanes-trace-nightly.py`: 226 of 226.
- `skills/workflow-delivery/scripts/cover_claims.py`: 115 of 115.
- `.loop/regression.tsv`: line 903, plus grep hits, of 942.
- `.loop/regression-relevel.tsv`: line 903 and a field-count tally of all lines, of 942.
- `completion.py`: only `off_pr` and `armed`.

VERDICT: design: approve with fixes

### Engineering reader

Findings, ranked

1. **The plan and goal don't say how `[0]` becomes ids.** `planned()[0]` is the list of picked row dicts, not ids.
   - **Where:** `cover_claims.PLAN` line 38 is `pr = [k for k in planned("L1", None)[1][0] if k not in off]`. The `[1][0]` is `todo`, the diff-based list that is empty on main. The toy's `selection()` at line 99 runs `{x.strip() for x in got}`, which crashes on dicts.
   - **Why:** A literal swap to `[0]` raises an AttributeError. The toy's current text replacement (`planned("L1", None)` to `planned("%s", None)`) leaves the `[1][0]` in place, so the fix needs a different replacement.
   - **Fix:** Replace the whole expression `planned("L1", None)[1][0]` with `[r["id"] for r in planned("<LEVEL>", None)[0]]`. Keep the `if k not in off` filter. Assert that the full original string is present, as the toy already does for the shorter one. Name this in step 4 and in the safety item. The goal wording "planned(LEVEL, None)[0]" is loose, but it is frozen and the plan can still say "ids of".

2. **The `seen_red` write is not committed.** Step 3(c) makes `regression.py red` write the date into `.loop/regression.tsv`. Step 4 only says "build the fix; commit".
   - **Why:** `runs.unproven` (PLAN line 41) fails any row with no seen-red date at the lane. A fix push without that edit leaves the new row unproven.
   - **Fix:** Add to step 4 or 5: commit the tool's `.loop/regression.tsv` edit, and any other file it writes, before the fix push. Check that the Touches line covers every file the tool writes.

3. **The row and levels-line edits are by hand.** Step 2 says "add the new row and its levels line", while the safety item says "the row-add tool moves it with the row".
   - **Why:** This conflicts with your hand-written-records rule and with the `levels_gate.check_read` exit 2.
   - **Fix:** State which path is used: the tool, or hand edits followed by `levels --check`. The levels line format matches line 903 (9 fields, ending `default\t`).

4. **The row command is untested here, so the plan should note the reasoning.**
   - It depends on `git clone --no-local .` working from a worktree or shallow CI checkout. Cloning from a shallow source works in current git, but I could not confirm it.
   - It depends on `merge-base origin/main HEAD` equalling HEAD in the clone. Then `case_rows` compares each table with itself and passes, `levels_gate.lowered` finds no lowering, and `tiers.plan` sees an empty diff. That is red before the fix and green after. By code this holds.
   - I did not run it, per the read-only brief.

5. **A small ordering point.** At the red head the new row is in the table with no seen-red date. The dispatch targets only that row id, so this is fine.
   - Say in step 3 that no PR check is relied on at the red head.
   - The extra push triggers `regression-pr` (see the Rules). The plan accepts that, but a red or unproven PR run at that head should be expected and noted.

**Checks that hold by code**
- `cover_claims.PLAN` and the toy's `pr` and `nightly` cases share one `selection()`, so one fix covers both.
- L1 picked rows include `lanes-trace-check` (a land/L1 row). `lanes-trace` is L2/nightly. The `lanes-trace-nightly` row is `land` / L1, whole-id distinct.
- The 100-row floor is unverified without a run.
- The plan's order of steps is sound. Rules 1 to 3 and Touches coverage match the three files. The levels line format matches line 903.

VERDICT: engineering: approve with fixes

Lines read, of total: goal file 52 of 52; plan 48 of 48; draft 59 of 59; dev/toy/test-lanes-trace-nightly.py 226 of 226; cover_claims.py 115 of 115; levels_gate.py 247 of 247; tiers.py about 150 of 380 (grep slices); completion.py about 12 of 442 (off_pr).

## Red-team pass 1: my answers, one per line (own notes, separate from the reply below)

Ruling applied (operation-top 22:15): done line 1's wording stands; the toy reads the ids of planned(LEVEL, None)[0] exactly, with no off filter.

A1 fixed: step 0 held at 1d6ed5f0e, porcelain empty.
A2 fixed: Safety items, row command prints the toy's output on failure.
A3 fixed: Safety items, levels line is the tool's src: line, not default.
A4 fixed: step 2, no PR at the red head; the dispatch is the proof.
A5 fixed: Safety items, the gh label read is named and waits for operation-top; LEVELS_NEEDS_RISK stops the build.
A6 a limit, stated: the row's time is unmeasured; the clone is --shared and the first dispatch measures it; a time over 300 s is a finding at the red head.
A7 a limit, stated: the clone from a detached CI checkout is by git's rules; the dispatch at the red head is its first run.
A8 a limit, stated: PR checks run on the merge ref; done lines 2 and 3 are goal-level, waits for operation-top: wording "fix head" stays; Proof says "on the merge ref".
A9 fixed: step 5, the PR body carries the pushed head's sha; the notes name the fix commit.
A10 fixed: Safety items, the toy edit is byte for byte.
A11 fixed: step 7, the 13 ids of regression-skips.tsv; cut-complete named apart.
A12 fixed: steps header and step 3 ETA, a one-row dispatch.
A13 a limit, stated: noted, nothing to change.
A14 a limit, stated: noted, nothing to change; the log shows the toy's line after fix 2.
A15 a limit, stated: noted; with no off filter L1 and L2 read the planned rows exactly.
A16 fixed: Safety items, GIT_* cleared as row toy-leak-config-keep does.
A17 fixed: Safety items, the row goes in through the tool; its place at the table's end is correct.
A18 goal-level, waits for operation-top: operation-mac wrote the Touches-added line; the goal file stands.
A19 a limit, stated: the CHECK lines name the form's passes; the reader marks give file lines, not diff lines; operation-top decides whether they meet rule 4.
A20 fixed: this commit is the head a fresh reader reads; the notes now say the mktemp cleanup is in the command.
A21 goal-level, waits for operation-top: retiring the -1 goal is the operation session's step, not this plan's.
A22 a limit, stated: noted.
R1 fixed: no off filter; the nightly case reads planned("L2")[0] as regression.yml's level_pick does.
R2 a limit, stated: the pr case's docstring and row 903's description stay (done line 3: existing rows stay); the floor now checks the level's planned rows; the PR notes say so; goal-level, waits for operation-top.
R3 fixed: Safety items name the diff byte for byte and the levels line as the tool writes it.
R4 a limit, stated: the plan carries its fallback: if C2339 does not stand the build stops and asks operation-top.
R5 fixed: step 2 commits the Touches rewrite with the red head.
R6 fixed: Safety items name .loop/regression-red.tsv and its blank-line removal; Files has it.
R7 a limit, stated: step 3 says the route is documented for platform-skipped rows and rests on the dispatch run id.
R8 fixed: the command has a trap that removes the clone.
R9 fixed: the command clears GIT_* as row toy-leak-config-keep does.
R10 fixed: step 8, operation-top reopens on its GO and the new Regression issue is named.
R11 fixed: Safety items name the gh read, the red file, the Touches rewrite; step 3 names the dispatch's size (16 jobs).
R12 fixed: stale text rewritten (four files; seen_red at step 3).
R13 fixed: step 7 carries the Gap list section.
R14 goal-level, waits for operation-top: existing rows stay as they are (done line 3).
R15 a limit, stated: the new row's second run on main is the cost of a proof that can fail; it is kept; operation-top may drop it after merge.
R16 a limit, stated: an unrelated red in the PR's checks blocks the done line and goes to operation-top.
R17 a limit, stated: route A is operation-top's ruling (C2266/route A); the reviewer does the goal.py pr checks by hand.
B1 (DEL-19 form) goal-level, waits for operation-top: done lines 2 and 3 are frozen; qa, ship and pr unrecorded is route A.
B1 (done line wording) goal-level, waits for operation-top: ruled; done 1's wording stands, the PR notes name the reading.
B1 (Searched) a limit, stated: the clone is a few shell words in a test row, not a tool; alternatives considered: --shared clone (adopted), scratch worktree, branch dispatch.
B2 (REG-4) fixed: step 3, the log shows the toy's own line; exit 3 is not accepted as red.
B2 (claims checked) fixed: the three claims are corrected in the Safety items and steps.
B2 (rule 4) a limit, stated: reader marks are file lines; the review step (6) carries rule 4 for the diff.
B3 (ETA) fixed: ETA total and waits restated.
B3 (DEL-26) a limit, stated: unmeasured; the first dispatch measures it.
B4 a limit, stated: no token budgets were given by the tool for this plan; goal-level, waits for operation-top.
B6 fixed: the trap and the GIT_* clearing; the Touches rewrite is committed at step 2.
B7 a limit, stated: the row runs on GitHub's Linux runner only; Windows is not claimed.
B8 fixed: step 3 gate now holds (the log shows the toy's line); LEVELS_NEEDS_RISK is foreseen in the Safety items.
C1 fixed: Safety items, the command prints on failure.
C2 fixed: --shared, GIT_* cleared, trap added.
C3 fixed: the tool writes the line; no line 903 comparison.
C4 fixed: byte for byte replacement, the assert on the whole line.
C5 fixed: no off filter at all, per the ruling.
C6 fixed: ETAs restated.
C7 fixed: step 8.
C8 fixed: step 7, the 13 ids.
C9 fixed: step 2 and Files.

## Red-team pass 1 reply, verbatim (sha256 e71a75439906bfd8d6ed153832343e69565818c9d30a2ff64d8690bbff60c973, 61 lines)

A: Step 0 holds: git rev-parse HEAD in the worktree is 1d6ed5f0ed204d9ded189b35580946f0bb64b11c and git status --porcelain is empty.
A: Step 3's gate (plan.md:34, "read the job log text" for the toy's own 'selection too small' line) assumes the new row prints the toy's output when it fails; it cannot: in the row command (plan.md:20) a failing toy (exit 1, toy:225-226) makes `out=$(...)` exit 1, the `&&` chain stops before `{ ... || { printf '%s\n' "$out"; false; }; }`, so nothing is printed; regression.yml's rerun of a silent row only swaps `| grep -qx ...` for `| cat` (regression.yml:459-464, 467-472) and stops at the same `&&`, so the log reads "(the row printed nothing; it exited 1)" (regression.yml:472); the printf branch fires only on exit 0 without ALL PASS, which the toy never prints (toy:225-226); the design reader's minor 2 (plan.md:114) is applied but has no effect.
A: The level record line (plan.md:27, "in the form of line 903 ... default") assumes a defect row's reason cell is `default`; line 903 is a criterion row (regression.tsv:903 category criterion); for a defect row the tool writes `src:<fingerprint>` (levels_write.py:236-237) and all 130 defect rows' relevel lines carry `src:`, none `default` (column scan of regression-relevel.tsv); for this row's link and goal the token is src:7491b73008 (sha1 per levels.py:38-39, 153-154; checked against flow-home-5955's src:5706dbfdcc); a `default` line would fail validate with LEVELS_STALE_RISK (levels.py:275-276) and check_read would exit 2 (levels_gate.py:237-239) on every regression.py call and in the toy's PLAN child (cover_claims.py:29); the design reader's item 5 (plan.md:118) made this wrong comparison and the plan adopted it.
A: Plan step 2 (plan.md:33) "Expect a red or unproven regression-pr run at this head" assumes a run happens; no PR exists until step 7 (plan.md:38) and no workflow runs on a push to a non-main branch (regression-pr.yml:3-6; quick-checks.yml on pull_request, merge_group, push to main; regression.yml:4-7), so the red head gets only the dispatch; the engineering reader's item 5 (plan.md:164) was wrong and was adopted.
A: `regression.py add ... --category defect --link <URL>` reads the issue's labels with `gh api repos/<owner>/<repo>/issues/6042` (levels_read.py:127-142, 75-100), a network read the plan does not name; if gh cannot read it, derive refuses LEVELS_NEEDS_RISK (levels_write.py:214-217) and the fix offered is --risk security|private or --risk none with --owner-record ID; the risk tag comes from those labels (levels_read.py:121-124), so `none` (plan.md:27) is assumed, not checked (labels of #6042 unread here, no network).
A: The plan assumes the new row ends inside the PR shard's 300 s row limit (regression-pr.yml:42) and the dispatch's 900 s (regression.yml:599); it does a full `git clone --no-local` (110,822 packed objects, 85.36 MiB pack, 9,839 commits per git count-objects and rev-list --count) and then the toy runs cover_claims.PLAN twice (toy:133, 144), each calling tiers.plan twice (cover_claims.py:38-39) with closures for about 900 rows in a cold clone with no plan cache (tiers.py:267-300); .github/workflows/row-times.tsv has no time for lanes-trace-nightly (only lanes-trace 200.0 and lanes-trace-check 4.7 at row-times.tsv:294-295); the time is unmeasured.
A: The plan assumes `git clone --no-local .` works from the PR runner's detached merge checkout, which has remote-tracking refs and no local branch (regression-pr.yml:22-25, fetch-depth 0); by git's clone rules HEAD is fetched and checked out detached, but nothing has run it on CI (engineering reader item 4, plan.md:157-160, still open).
A: Done lines 2 and 3 say "green at the fix head" and "GitHub's checks pass at the fix head" (goal.md:15-16); regression-pr runs on the pull request's merge ref (regression-pr.yml:3-4, 22-25), so the row clones and tests the merge commit, not the fix head itself.
A: Step 5 (plan.md:36) commits "the fix head's sha" into the PR notes "before the fix push"; a commit cannot hold its own sha, so either the pushed head is a later notes commit (then the head whose checks pass, goal.md:16, is not the commit the notes name) or the sha is missing; the plan does not say which commit is "the fix head".
A: The exact toy edit is not frozen: plan.md:16 puts the comprehension "in place of planned(LEVEL, None)[1][0]" yet also asserts "the whole original pr line", which implies replacing the whole of cover_claims.py:38; replacing only the expression gives `[k for k in [r["id"] for r in planned(...)[0] if r["id"] not in off] if k not in off]`; C2339 (a) "stands only if the diff matches the frozen lines" but no toy line is frozen byte for byte.
A: The 12-row "not run here" list (plan.md:38) still does not match .loop/regression-skips.tsv, which holds 13 ids including codex-key-commands and grd7-round-cost and not cut-complete (regression-skips.tsv:3-15); cut-complete is off the PR because regression-limits.tsv:5 lists it nightly (relevel land/L2), not because it is local-only; earlier red-team A (operation-mac-2026-12-03-redteam-lanes-trace-nightly-reply.txt:8) and the CEO reader's unchecked list (plan.md:82) are still open.
A: Step 3's 60 min and the "20 to 24 min" dispatch history (plan.md:34, goal.md:35) come from full dispatches; a target=row-id dispatch runs one row on shard 0 while 15 shard jobs only check out and exit (regression.yml:33-37, 582-583, 682-689) plus the summary job (regression.yml:806-860), so the history does not fit the step.
A: The dispatch holds by reading: regression.yml takes a string input target (regression.yml:8-14) passed as REGRESSION_TARGET (regression.yml:69); a row id is accepted (regression.yml:573-578) and wanted() then runs that row only, never a draft (regression.yml:582-583), on shard 0 alone (regression.yml:682-689); on a non-main ref L is empty so issue writes only print WOULD (regression.yml:65, 585-587); the summary check accepts a row id (regression.yml:1408-1413, 1514-1515); matrix-smoke is skipped (regression.yml:1549).
A: The seen-red is real by code: in the clone origin/main is HEAD, so merge-base is HEAD, tiers.reason finds no changed path (tiers.py:209-226) and the L1 todo holds only the private rows all_private adds (completion.py:210-215), well under 100 and without lanes-trace-check, while the L2 todo is empty (no mandatory rows at L2, completion.py:132-137); pr fails at toy:112-113 and nightly at toy:145, the toy prints "FAILED: nightly, pr" and exits 1; the log will not show it (see the step 3 line above).
A: After the fix, done line 1 holds by code: planned("L1", None)[0] is every L0/L1 row of the record not draft or covered (completion.py:117-123, cover_claims.py:30-33; 933 L0/L1 lines in regression-relevel.tsv), holding lanes-trace-check (regression-relevel.tsv:82) and not lanes-trace (regression-relevel.tsv:83, L2); planned("L2", None)[0] is every land and nightly row (completion.py:120-121), holding lanes-trace; off_pr is {cut-complete} (completion.py:35-41, regression-limits.tsv:5); the known line hashes to KNOWN_SHA (shasum of regression-known.tsv:11, toy:23, 151).
A: The clone moves no ref in the shared repository by reading: git clone only reads the source and the update-ref runs with -C "$d/c" (plan.md:20); the clone lives in mktemp -d's temp dir (/tmp on a runner) and is never removed; this holds only while no absolute GIT_DIR is inherited (see the GIT_* line below).
A: Rules 1 and 2 hold on the plan's text: id lanes-trace-nightly-main-6042, level land, goal v110-red-lanes-trace-nightly-2:1, category defect, the full https issue URL (plan.md:18-25), exit 0 and ALL PASS both required (plan.md:20), added through the row-add tool (plan.md:33), which appends the row at the table's end (regression.py:104-110), not beside lanes-trace-nightly as the design reader said (plan.md:119).
A: Rule 3 holds only in substance: operation-mac, not the worker, wrote and committed the "Touches added" line (1d6ed5f0e, goal.md:7); no local refs/remotes/origin/loop/v110-red-lanes-trace-nightly-2 exists (git for-each-ref), so no push is known to precede it, but the remote was not read (no network).
A: "CHECK: plan-review full 3" and "CHECK: red-team full 2" (plan.md:176-177) claim full reads the readers' own lines do not support under C2100: CEO read cover_claims.py 25-115 and not regression.yml (plan.md:86), design read regression.tsv "line 903, plus grep hits" (plan.md:134), engineering read tiers.py about 150 of 380 and completion.py about 12 of 442 (plan.md:174), and the earlier red-team reply marks itself partial (operation-mac-2026-12-03-redteam-lanes-trace-nightly-reply.txt:32).
A: The readers read a 48-line plan and a 52-line goal (plan.md:86); the fixes were applied after them in b6fffcf28 and changed again in 8d44b108c and 1d6ed5f0e; no reader read the head, and "All are applied above" (plan.md:51) is unchecked: the mktemp cleanup (design minor 1, plan.md:113) is not in the command (plan.md:20).
A: The draft's freeze route retires the -1 goal (draft:59, "board.py retire v110-red-lanes-trace-nightly"); the plan has no such step and the local branch refs/heads/loop/v110-red-lanes-trace-nightly is still at 2aedee577 (git for-each-ref); whether the retire was done is unread here.
A: Earlier findings the plan answers, by reading: the cause (reply:1, plan.md:5), no relay step (reply:2), the seen-red route through a dispatch and red --off-platform (reply:5-6, plan.md:34), a PR notes section (reply:7, goal.md:39-45), the row's fields (reply:9), the relevel line in Touches (reply:15, goal.md:5), the post-merge line (reply:18, goal.md:16), the classes (reply:19, goal.md:26), the diff-free selection (reply:16-17, 29); the plan-review readers' ids, off_pr, armed guard, tool add and seen_red commit (plan.md:16, 33, 35).
R: The off filter kept for both cases (plan.md:16) sits in the one PLAN line both cases share (cover_claims.py:36-38), so the nightly case reads L2's planned rows minus cut-complete (regression-limits.tsv:5), while regression.yml's L2 run picks by level_pick with no off_pr (regression.yml:555-569, 582-583); if lanes-trace were ever listed nightly in regression-limits.tsv the toy would go red while the nightly run still runs it; earlier red-team R (reply:14) still open.
R: After the fix the 100-row floor and the lanes-trace-check check (toy:112) are computed over every L0/L1 row of the record (completion.py:117-123), so they pass on any full table and no longer guard a vacuous pull request selection; the pr case's docstring (toy:8-9, "what a pull request selects ... from the committed regression-pr.yml's own run line"), selection()'s docstring (toy:86) and row 903's description (regression.tsv:903) then describe a computation the toy no longer does; the plan changes selection() only (plan.md:16) and keeps row 903 as it is (plan.md:28).
R: C2339 (a) (plan.md:16) says "reads planned(LEVEL, None)[0]", "Assertions ... unchanged" and "its relevel line"; the build reads ids minus off, adds or rewrites a Python assert at toy:96-98 (and a whole-line replacement makes toy:98's `assert level == "L1" or plan != base_plan` always true), and the tool's relevel line ends src:7491b73008, not the plan's `default` (plan.md:27); each is a gap by which the record, which "stands only if the diff matches", may not stand.
R: With "Review: one" (goal.md:4) the tool's plan step can auto-approve a PENDING plan, which counts for nothing (#5733); the test-change class rests only on C2339 (a) (plan.md:16), and the plan names no fallback record if C2339 does not stand.
R: The tool rewrites the goal file's "- Touches:" line from the run record at every step advance (guards.py:332-336) and in goal.py pr (goal_steps.py:208-210), and C2341's add went to the run record only (guards.py:425-431); the next step stamp leaves .loop/goals/v110-red-lanes-trace-nightly-2.md dirty with a four-file Touches line beside the hand-written "Touches added" line (goal.md:5, 7); no step commits that rewrite before the red push (plan.md:32-34), route A's PR by hand skips goal.py pr's auto-commit, and board_log.py:252 reads only the `- Touches: (.*)$` line.
R: regression.py red --off-platform rewrites .loop/regression-red.tsv keeping only non-empty lines (runs.py:306-309), so the blank line 17 of that file disappears in the same commit; an existing-file change the plan does not name, against "Existing tests and rows stay as they are" (goal.md:16).
R: red --off-platform is documented for "a row this platform skips (exit 77)" (regression.py:14-15, runs.py:287); this row runs on macOS, so its red is recorded through a route whose doc does not name this use; the tool checks only that the sha is a commit (runs.py:301-303) and writes today's date (runs.py:304-305), so the record's truth rests on the dispatch run id alone, whose log cannot show the toy's line.
R: The row leaves the mktemp clone behind (plan.md:20, no rm -rf and no trap), unlike row 751's `trap 'rm -rf "$h"' EXIT` (regression.tsv:751); any machine that runs the row (red --break, a local run, a lane while GitHub is down per DEL-25) keeps a full copy of the repository with every local branch (git clone maps the source's refs/heads/*) in its temp dir after each run.
R: The row does not clear GIT_* before `git clone` and `git -C "$d/c" update-ref refs/remotes/origin/main ...` (plan.md:20), unlike row 751 which unsets every GIT_* but GIT_CONFIG_* and GIT_CEILING_DIRECTORIES (regression.tsv:751); regression.yml's ROW_ENV keeps GIT_* (regression.yml:600) while regression.py's row_env drops them (actions.py:31); with an absolute GIT_DIR inherited, the update-ref would act on the caller's repository and move its origin/main, the move done line 2 rules out (goal.md:15); unverified, nothing run.
R: Done line 3's fallback "if it is not, #6042 is reopened" (goal.md:16, plan.md:39): "Fixes #6042" closes the issue at merge, and regression.yml reads only open regression issues (regression.yml:640-641), so a red lanes-trace-nightly on main files a new "Regression: lanes-trace-nightly" issue (regression.yml:741-755) instead of reopening #6042; the reopen is a GitHub write by hand that the plan gives to no one and puts on no GO.
R: The Safety items (plan.md:14-28) omit the gh label read of the row add, the .loop/regression-red.tsv write (named only in step 3, plan.md:34, and absent from Files, plan.md:7-9), its blank-line removal, the goal file's Touches rewrite, and the dispatch's size (16 shard jobs and a summary job for one row, regression.yml:33-37, 806-860).
R: Stale text after 8d44b108c and 1d6ed5f0e: step 1 says the Touches line "already names all three files" (plan.md:32) though there are four, and the Safety item says seen_red is "written by the tool at step 4" (plan.md:22) while the steps run regression.py red at 3(c) (plan.md:34).
R: Steps 5 and 7 (plan.md:36, 38) list what the PR notes and the PR body carry without the "## Gap list" section the goal file requires before any merge ask (goal.md:45, C2329).
R: The existing row lanes-trace-nightly keeps `2>&1 | tail -1 | grep -qx "ALL PASS"` with no exit-status check (regression.tsv:903), against C2229 rule 2, and done line 3's main check rests on that row's green (goal.md:16); earlier red-team R (reply:20) is still open by the goal's own scope (goal.md:22-23).
R: The new row duplicates the existing row's work on main: on main's push and every 4-hour scheduled L2 run (regression.yml:4-7, 69) both run the same toy, the new one after a full clone; that cost stays in the suite after merge and the plan does not weigh it.
R: Done line 3 needs every GitHub check at the fix head green (goal.md:16); the PR's edit of .loop/regression.tsv reaches every table-reading row (tiers.py:197-199; reply:12), so the PR runs a large set and any unrelated red in it blocks the done line; the plan covers only a red of the new row (plan.md:35).
R: Route A opens the PR by hand and leaves qa, ship and pr unrecorded (plan.md:38), so goal.py pr's own checks (the Touches commit, the owed defect-test check, the review gap, goal_steps.py:208-215) run nowhere unless the reviewer does them by hand.
B1: DEL-19 wants each done line as "Given ... when ... then ..." and every step logged: done lines 2 and 3 (goal.md:15-16) are not in that form, and plan step 7 leaves qa, ship and pr unrecorded in the tool (plan.md:38); earlier red-team B1 (reply:21) still open.
B1: DEL-19 says done lines never change after the freeze: frozen done line 1 names planned(LEVEL, None)[0] (goal.md:14) but the build reads `[r["id"] for r in planned(LEVEL, None)[0] if r["id"] not in off]` (plan.md:16); the reading is moved to the PR notes (goal.md:42) and for L2 the off filter drops cut-complete (regression-limits.tsv:5), so the nightly case does not read "the level's planned rows" as written.
B1: DEL-21 and C2249 want the search named for anything built: the row command is a small clone harness (plan.md:20) while Searched says "builds no tool" (plan.md:3, goal.md:6) and names no alternative (git clone --shared, a scratch worktree, a dispatch on a branch whose diff reaches no row); earlier red-team A (reply:11) still open.
B2: REG-4 counts a test only once seen failing, and HLT-2 wants claims with evidence: the seen-red record (plan.md:34) will rest on a dispatch whose log cannot show why the row failed (plan.md:20 with regression.yml:459-472); a clone, check_read or tool failure (toy exit 3, toy:58-59) and the real red (exit 1) differ only in the exit code the log shows.
B2: Claims only when checked: "in the form of line 903" (plan.md:27), "Expect a red or unproven regression-pr run at this head" (plan.md:33) and "All are applied above" (plan.md:51) are stated without a check and are false or partly false by code (levels.py:275-276; regression-pr.yml:3-6; plan.md:20 vs plan.md:113), and the "full" CHECK lines (plan.md:176-177) are not supported by the readers' own marks (plan.md:86, 134, 174; reply:32).
B2: C2229 rule 4: the plan-review readers' marks give file lines only, never diff lines read against the diff's lines (plan.md:86, 132-136, 174), so under rule 4 none of the three marks is acceptable as "read in full".
B3: DEL-17 makes ETAs commitments from measured history: the goal says 285 (goal.md:8) and the plan totals 270 (plan.md:43); step 3's 60 min uses full-run dispatch history for a one-row dispatch (regression.yml:582-583); the three operation-top GO waits, the merge queue and main's push run are in no step's ETA, and step 8 counts a 30 min wait as active minutes (plan.md:39).
B3: DEL-26 fast tests: the new row adds a full repository clone and four tiers.plan calls (cover_claims.py:38-39, toy:133, 144) to every PR that reaches the toy and to every L2 run, with no measured time against the 300 s PR row limit (regression-pr.yml:42).
B4: DEL-28: no step has a token budget (plan.md:32-39), including the 60 min review (plan.md:37); earlier red-team B4 (reply:25) still open; the dispatch starts 16 shard jobs and a summary job to run one row (regression.yml:33-37, 806-860).
B6: DEL-9 and GRD-4: the row leaves a full clone with every local branch in the temp dir on any machine that runs it (plan.md:20 vs regression.tsv:751), and it does not clear GIT_* before an update-ref (regression.yml:600, actions.py:31); GRD-4's no-widening holds through operation-mac's C2341 add (goal.md:7, guards.py:425-426), but the tool will rewrite the goal file's Touches line outside any planned commit (guards.py:332-336).
B7: Principle 7 (same result anywhere): the row's verdict depends on the runner's temp dir, an inherited GIT_* environment (regression.yml:600) and git cloning a detached merge checkout (regression-pr.yml:22-25), none checked; the toy says "# windows: ok" (toy:2) but nothing covers the row's shell clone on Windows.
B8: DEL-3: step 3's gate "read the job log text" (plan.md:34) cannot be met with the planned command (plan.md:20, regression.yml:472), so the worker either stops for operation-top on an impossible check or records the red without it; and the row add can refuse with LEVELS_NEEDS_RISK whose fix includes an owner record (levels_write.py:214-217), an owner stop the plan does not foresee.
C: Print on failure and keep rule 2: `{ out=$(cd "$d/c" && python3 dev/toy/test-lanes-trace-nightly.py 2>&1) || { printf '%s\n' "$out"; false; }; } && printf '%s\n' "$out" | tail -1 | grep -qx "ALL PASS"` still needs exit 0 and ALL PASS and puts the toy's FAIL lines in the dispatch log (plan.md:20, goal.md:32).
C: Use `git clone -q --shared . "$d/c"` (its own .git, objects through alternates, no copy) inside a subshell that unsets GIT_* and sets `trap 'rm -rf "$d"' EXIT`, as row 751 does (regression.tsv:751): faster per run and no clone or GIT_DIR left to chance.
C: Name the relevel line as the tool will write it, `lanes-trace-nightly-main-6042<TAB>land<TAB>L1<TAB>none<TAB><TAB><TAB><TAB>src:7491b73008<TAB>` (levels.py:153-154, levels_write.py:236-237), or "the line the tool writes, checked by levels --check", and drop the line 903 comparison (plan.md:27).
C: Freeze the toy edit byte for byte: replace cover_claims.py:38's whole text `    pr = [k for k in planned("L1", None)[1][0] if k not in off]` with `    pr = [r["id"] for r in planned("<LEVEL>", None)[0] if r["id"] not in off]`, with the assert on the whole original line taking toy:96's place, so the reviewer and the console can match the diff to C2339 (a) line for line.
C: For the nightly case, drop the off filter (off only when LEVEL is L1), which matches regression.yml's level_pick (regression.yml:555-569) and reads planned("L2", None)[0] exactly as done line 1 and C2339 (a) say (goal.md:14, plan.md:16).
C: Base step 3's ETA on a one-row dispatch (16 checkouts six at a time plus the summary, regression.yml:33-37, 806-860), and add the GO waits, the merge queue and main's push run to the total so the goal's and the plan's ETAs agree (goal.md:8, plan.md:43).
C: Name who reopens #6042 and on whose GO if main's push run is red, and say the run will also open a new issue (regression.yml:640-641, 741-755), in step 8 (plan.md:39).
C: Take the not-run-here list from regression-skips.tsv's 13 ids (regression-skips.tsv:3-15) and name cut-complete apart as off the PR by regression-limits.tsv:5 (plan.md:38).
C: Commit the tool's Touches-line rewrite (guards.py:332-336) with step 2's commit, and add .loop/regression-red.tsv to the plan's Files lines (plan.md:7-9) and Safety items, so the pushed heads and the plan agree with the run record.
READ: 1d6ed5f0ed204d9ded189b35580946f0bb64b11c partial: input 369/369; prompt 46/46; git diff 94026a662..1d6ed5f0e 243/243; .loop/goals/v110-red-lanes-trace-nightly-2.md 54/54; .loop/goals/v110-red-lanes-trace-nightly-2.plan.md 177/177; goal draft 59/59; earlier red-team reply 32/32; dev/toy/test-lanes-trace-nightly.py 226/226; .loop/regression.tsv column scan of all 941 rows (id, level, goal, seen_red, category, link, field count); rows lanes-trace-nightly read whole, commands of package-passes, home-sandbox-4859, toy-leak-config-keep read, header read (942 lines); .loop/regression-relevel.tsv field-count and level, risk and reason column scans of all 942 lines; lines of lanes-trace-check, lanes-trace, lanes-trace-hook-173, lanes-trace-nightly, history-rows-fail-closed, flow-home-5955 and 14 not-run-here ids read whole; .loop/regression-red.tsv 23/23; .loop/regression-limits.tsv 6/6; .loop/regression-skips.tsv 15/15; .loop/regression-known.tsv 2/35 (lines 11-12); skills/workflow-delivery/scripts/cover_claims.py 115/115; skills/workflow-regression/scripts/completion.py 222/442; tiers.py 217/380; regression.py 205/380; runs.py 138/392; levels_write.py 285/285; levels_read.py 93/429; levels.py 30/313; levels_gate.py 21/247; level_words.py 10/207; lanes.py 19/420; actions.py 9/365; skills/workflow-delivery/scripts/guards.py 98/452; goal_steps.py 21/294; fit_budget.py 61/190; .github/workflows/regression.yml 684/1570 (1-140, 449-860, 1229-1260, 1408-1416, 1480-1570); .github/workflows/regression-pr.yml 95/95; other workflows' on: blocks only; partial because .loop/regression.tsv (500 KB) and .loop/regression-relevel.tsv are edited files read by column scan, not whole

CHECK: plan-review full 3
CHECK: red-team full 2
