# Plan: v110-after-untested-proof (task 21, goal 1; owner o1183, o1198)

Goal: prove main after the untested merges of tasks 20 and 3 and name every finding. It changes no code: its output is an evidence file and the issues, filed only after operation-mac and top agree the list. The three done lines are frozen in the goal file; the design is owner-approved, so no idea step ran.

Files: .loop/goals/v110-after-untested-proof.plan.md, .loop/goals/v110-after-untested-proof.evidence.md, .loop/goals/v110-after-untested-proof.md
Lines: about 120
Gates: the evidence file names every red row with its source (run id or local RESULT line); every proposed issue names the merged commit and is scanned before it is shown to operation-mac; `docs.py check` output is pasted whole; no code, no config, no ruleset, no push, no real-gh write, no lane; the skips rows run one at a time through `regression.py run --ids ID` only on operation-mac's word.
Classes: none

## What runs, in order

1. The merge. One local merge commit of origin/main (71ee5f1bb) into the branch is already made (714bf2007, no conflict); nothing is pushed.
2. GitHub half (done line 1), read-only: `gh run view` of the run that covers 3c31fa075 (run 46204016522 is a FINISHED full push run at 71ee5f1bb, conclusion failure, not the proof (TD2955); the run to read covers 3c31fa075: push run 46206233855, or the first run finishing at 3c31fa075 or later; waited for, not polled) and of run 46200263921 (at 14437c760: its 44 FAIL rows are in operation-mac's notes file fails-46200263921.txt). Each failing row of the later run is listed with its job and its first failure line; a row that is in the first run's list but green in the later one is marked fixed. No re-run, no dispatch.
3. Local half (done line 1): the rows of .loop/regression-skips.tsv (the machine-bound ones), each ONE AT A TIME through the tool, only on operation-mac's word (one heavy job; Codex app, Chrome and swap checked by operation-mac); codex-key-commands is SPENT and never rerun live. Each RESULT line goes into the evidence file.
4. Before and after (done line 2): a row counts as broken by the merges when it is red in step 2 or 3 and green on ab24021ef. "Green on ab24021ef" is read from evidence that exists (the scheduled full run's result at or before that commit, the regression-runs record, the committed row times), never by running the row on ab24021ef. For each such row the merged commit that broke it is named by reading `git log ab24021ef..71ee5f1bb` over the files the row reads (`regression.py reads ID`); when the cause is not clear from reading, the row is listed as "cause unknown" with the commits that touch its files, and no run is made to find out.
5. The issues (done line 2): one issue per broken row is DRAFTED in the evidence file (title, the row, the run link, the failing lines, the merged commit, facts only); each draft passes the tool's scan (`private.py`) before operation-mac sees it; nothing is filed until operation-mac and top agree the list (a real-gh write).
6. The docs check (done line 3): `docs.py check` on this tree (main plus this goal's own files) is run once and every line it prints is pasted into the evidence file with its page; stale pages are named as stale, not fixed.
7. Review: one read of the evidence file against the done lines. No code changes, so no row of ours is added.

## Risks and stops

- Run 46204016522 is a FINISHED full push run at 71ee5f1bb, conclusion failure, not the proof (TD2955); the run to read covers 3c31fa075: push run 46206233855, or the first run finishing at 3c31fa075 or later. If none has finished when step 2 comes, the goal waits; it does not poll and does not read a partial run as the result.
- Interactions known from the console: main's `dev/package.py --static` fails (goal 0 of task 16) and docs has stale pages; both are findings here (line 3), not things to fix.
- Not read: flow.json, hooks, the scan's own list. No config change (auto_approve stays false), no push, no PR before operation-mac says.

## FINAL TEXT (after the two reads; it replaces earlier wording where they differ)

- Files written: only this plan and the evidence file; the goal file gets a PR notes section and its done lines are never touched.
- Classes of a red row (step 4), by run-id evidence only: BROKEN (red after the merges, with evidence it was green on ab24021ef, and a clear commit by reading the diff); BASELINE UNKNOWN (red now, no evidence at ab24021ef: listed, NO issue); FLAKY OR ENVIRONMENT-BOUND (passes in one run and fails in another, or red under the memory floor: tagged with free_gb when known); CAUSE UNKNOWN (broken but no clear commit: the commits that touch its files are listed, and this is not a blame). A row red in one half (GitHub) and green in the other (local) is listed with both results and counts as red. A row red in the older run and green in the newer is FIXED. Never write PASS or "green on ab24021ef" without the exact run id or command; a partial local run is called partial.
- The GitHub half: line 1 says "GitHub's scheduled full run"; run 46204016522 is a FINISHED full push run at 71ee5f1bb, conclusion failure, not the proof (TD2955); the run to read covers 3c31fa075: push run 46206233855, or the first run finishing at 3c31fa075 or later. If that run does not finish, or ends red from the environment, the goal stops and reports and line 1 stays open; the log is read with `gh run view --log-failed` (read-only), and the 44 FAIL rows of run 46200263921 are read from the run itself (the notes file fails-46200263921.txt in operation-mac's notes folder is a cross-check, read only).
- Issues (line 2): drafted only; the filing is a real-gh write after operation-mac and top agree the list; until then line 2 stays open. The scan runs over the WHOLE evidence file and over every draft; a private refusal is named by kind, never quoted.
- Docs check (line 3): run once BEFORE the evidence file is written into the tree, on main plus the goal's two plan files; findings from the goal's own files are marked as such; stale pages are named, not fixed.
- Build notes: check `regression.py reads ID`, `run --ids` and `docs.py check` take the arguments written here before using them.
