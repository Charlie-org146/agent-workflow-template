# Task 21 (owner o1183), goal 1, Prove main after the merges: tasks 20 and 3 landed on main without their test runs; this goal proves main as it stands and names every finding. It changes no code.

- Slug: v110-after-untested-proof
- Review: one
- Touches: .loop/goals
- ETA: 265 active minutes (estimate 210m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. One full test run of main after both merges: GitHub's scheduled full run (every row except the skips list), plus the local run of the skips rows on the Mac. Every red row is named.
2. Each red row that fails on main after the merges and passed before them (on ab24021ef) gets an issue naming the merged commit that broke it.
3. The docs check runs on main, and every finding is named.

## PR notes

Release v1.1.1 (moved from v1.1.0: console R26 C1386, ledger o1299)
DL2 is not fully met (console C1405, ledger o1301): #5975 cut-fails-checks is cause unknown (follow-up dlf v110-after-untested-proof-other-1) and #6045 cut-complete is pending its one alone run on clean main 00a06a49; the other rows have a named commit with evidence (#6041, #6043, #6044 by 993f9dcb2; #5976 by 3c31fa075); #6042 is not applicable. DL3 is met. The cause comments are posted on #6041, #6043, #6044, #5976, #6045 and #5975 (links in the evidence file); #6045's comment says cause unknown, and its one alone run is pending until swap is under 85% (that pending run is not yet on the issue).
Done line 1 accepted by operation-top TD2989 (11-28), on the push-run reading under console C351, confirmed by console C452; the terms (4 UNRUN rows named, skips run as is, ls-narrow-triggers rerun) are those in evidence commit 01c4c8fe8.
Hold answered by operation: #6038 v110-ci-row-issues merged 79c700d87; main run 46788446261 filed row issues.
TD2955: 46204016522 is a finished full push run at 71ee5f1bb (failure), not the proof; the run read covers 3c31fa075 (46206233855 or the first run finishing at 3c31fa075 or later). plan.md lines 13/22/30 stay as recorded and are superseded by TD2955.

## Verify by hand

1. Open the evidence file's Status block (.loop/goals/v110-after-untested-proof.evidence.md). Expect: DL1, DL2 and DL3 read as in the PR notes (DL1 accepted per TD2989/C351/C452; DL2 not fully met per C1405; DL3 met).
2. Open the 6 posted comments (#6041, #6043, #6044, #5976, #6045, #5975) and the #6044 correction. Expect: each names a commit or "cause unknown", as listed in the evidence file.
3. On main, run `python3 skills/workflow-docs/scripts/docs.py check`. Expect: it prints "DOCS OK".
