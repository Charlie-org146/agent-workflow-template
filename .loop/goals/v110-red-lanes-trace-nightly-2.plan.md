# Plan: v110-red-lanes-trace-nightly-2 (#6042)

Searched: none needed (fixes our own code; builds no tool).

Cause (by code, red-team reply): the toy's selection() returns cover_claims.PLAN's "pr" list, the diff-based todo, which is empty on main where HEAD equals origin/main; so the pr and nightly cases fail at that one shared check. The job log holds only "FAILED: nightly, pr"; nothing more is needed.

Files: dev/toy/test-lanes-trace-nightly.py
Files: .loop/regression.tsv
Files: .loop/regression-relevel.tsv
Lines: 20
Gates: GitHub's checks at the exact head; one dispatch for the seen-red step; main's first regression.yml push run after merge
Classes: a test change (the toy's selection), a new test row, its levels line, one extra push and one dispatch, each push and dispatch on operation-top's GO

## Safety items (named for the console's rule-7 record)

- Test file edited: dev/toy/test-lanes-trace-nightly.py, selection() only: the PLAN replacement reads the ids of planned(LEVEL, None)[0] (the level's planned rows, which are row dicts) as [r["id"] for r in planned(LEVEL, None)[0] if r["id"] not in off] (the off_pr filter and the armed guard that returns None stay), in place of planned(LEVEL, None)[1][0]; the toy asserts the whole original pr line is present, as it already does for the level word. Rule-7 record C2339 (a): "the toy's selection reads planned(LEVEL, None)[0], not the diff todo. Assertions, the 100-row floor and the lanes-trace-check check stay unchanged. New defect row #6042 and its relevel line. APPROVED, a test change, not a loosening." It stands only if the diff matches the frozen lines. The reading as ids is named in the PR notes. Every assertion, the 100-row floor and the lanes-trace-check check stay as written; a small selection still fails.
- Row added in .loop/regression.tsv (tab-separated; columns id, level, command, goal, seen_red, description, category, link):
  id lanes-trace-nightly-main-6042
  level land
  command: d=$(mktemp -d) && git clone -q --no-local . "$d/c" && git -C "$d/c" update-ref refs/remotes/origin/main "$(git rev-parse HEAD)" && out=$(cd "$d/c" && python3 dev/toy/test-lanes-trace-nightly.py 2>&1) && { printf '%s\n' "$out" | tail -1 | grep -qx "ALL PASS" || { printf '%s\n' "$out"; false; }; }
  goal: v110-red-lanes-trace-nightly-2:1
  seen_red: written by the tool at step 4 (regression.py red), never by hand
  description: Given a clone of HEAD whose origin/main is HEAD (main's empty diff), when the lanes-trace-nightly toy runs there, then it exits 0 and prints ALL PASS.
  category defect
  link https://github.com/Charlie-org146/agent-workflow-template/issues/6042
  The output is captured first (`out=$(...) &&`), so a toy that fails never reads green (rule 2). The clone has its own .git; no ref in the shared repo moves.
- Level record line in .loop/regression-relevel.tsv (tab-separated, in the form of line 903): lanes-trace-nightly-main-6042<TAB>land<TAB>L1<TAB>none<TAB><TAB><TAB><TAB>default<TAB>. The row-add tool moves it with the row; without it levels_gate.check_read exits 2 on every shard.
- The existing row lanes-trace-nightly and every other row stay as they are.

## Steps (ETA per step, active minutes; history: a dispatch 20 to 24 min, a regression-pr run 24 to 27 min, 52 at most)

1. Commit the goal file's sections and this plan (5m). The Touches line is already in the committed goal file before any push (C2229 rule 3); it already names all three files.
2. Build the red head (25m): add the new row and its levels line only, no toy fix, through the row-add tool so the levels record moves with the row (never by hand); commit; the console's rule-7 record C2339 exists. Expect a red or unproven regression-pr run at this head; no PR check is relied on there, only the dispatch.
3. Seen-red step (C2296), each push and dispatch on operation-top's GO (60m): (a) one extra push of the red head by one explicit refspec to this goal's own branch; (b) one dispatch of regression.yml on that branch with target set to the row id only (20 to 24 min); (c) `regression.py red lanes-trace-nightly-main-6042 --off-platform --runner linux-ci --commit <red sha>` (it writes .loop/regression-red.tsv, which needs to be in Touches: the tool refused my touches --add, so operation-mac must add it, C2341); the dispatch run must show the new row failed from the toy's own 'selection too small' line (read the job log text, not just the red mark), not from a clone or harness error. The PR notes name the extra push and the dispatch run id.
4. Build the fix (20m): selection() change in the toy, as named above; commit it together with the tool's own .loop/regression.tsv edit that wrote the seen_red date (and any other file the tool wrote, all inside Touches) before the fix push. A red at the fix head is investigated first, not treated as a toy bug.
5. Write "## PR notes" in the goal file and commit it before the fix push (10m): first line Fixes #6042 (https://github.com/Charlie-org146/agent-workflow-template/issues/6042); the red sha, extra push, dispatch run id, the red record line, the fix head's sha; the test and row changes by name; the not-run-here list; the board.py note line.
6. Review (60m): one review pass; the reviewer checks the new row names #6042 (rule 1) and its read mark states lines read and diff lines (rule 4).
7. Route A (60m including the regression-pr run of 24 to 27 min): push the named head by one explicit refspec on operation-top's GO (R20), never --no-verify; open the PR by hand from the goal file's "## PR notes" after the private scan on the exact body text; the PR body says "Fixes #6042" and names these 12 local-only rows "not run here": aut-email-secrets, cut-complete, ls-judge-login, ls-log-bounded, ls-narrow-triggers, ls-nothing-in-repo, ls-plist, ls-private-no-workflow, ls-private-tick, ls-size-budget, ls-usage-steps, package-rows-tracked (read against regression.yml and the PR's checks at the fix head); a board.py note with the PR url and head; qa, ship and pr stay unrecorded in the tool.
8. After merge (30m wait): open main's first regression.yml push run; row lanes-trace-nightly must be green, else #6042 is reopened.

Rule-7 record C2339 is cited in the goal file's PR notes.

Total ETA: 270 active minutes (goal file says 285).

## Proof

Never locally (C2268). GitHub's checks at the exact fix head pass; the seen-red dispatch shows the new row failed at the red head and it passes at the fix head; main's first push run after merge shows lanes-trace-nightly green. A green PR alone proves nothing about main, since the PR's own table edit makes the old toy pass.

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

CHECK: plan-review full 3
CHECK: red-team full 2
