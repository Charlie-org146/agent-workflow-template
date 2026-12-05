# Main's matrix-smoke passes again: routine health-round's runbook lives in How-to-use-Health.md and matrix-smoke reads it there (#6071)

- Slug: v110-red-health-runbook-2
- Review: one
- Touches: dev/toy/matrix-smoke.py, docs/wiki/How-to-use-Health.md, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-red.tsv, docs/wiki/How-to-use-Automation.md, README.md, docs/wiki/Home.md, docs/wiki/Principles.md, docs/wiki/How-to-use-Setup.md, docs/wiki/system-design-by-principle.svg, docs/wiki/system-design-by-feature.svg
- Searched: none needed; a fix to our own toy and page, with nothing outside to adopt (C2328).
- Touches added (C2341, goal.py touches by operation-mac): .loop/regression-red.tsv
- Touches added (C2354, goal.py touches by operation-mac): docs/wiki/How-to-use-Automation.md (generated block only, by the docs tool's render)
- ETA: 500 active minutes (estimate 397m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Given routine health-round, the first routine in .loop/routines.tsv, when matrix-smoke's runbook step resolves it, then it finds a "### health-round" block under "## Runbooks" in docs/wiki/How-to-use-Health.md whose Steps line names what the round runs. docs/wiki/Health.md stays a pointer page and is not edited.
2. That block is a byte copy of dev/toy/fixtures/Health.md lines 18 to 25 (the "### health-round" line and its seven fields: Serves, Schedule, Steps, Full run, Output, Never and Check, as they stood before #5969). It replaces the one sentence under "## Runbooks" that points to the Health page. The plan quotes the exact new lines; they go to the console before merge (C2304), and to the owner only if they change what the Health page promises.
3. dev/toy/matrix-smoke.py's runbook step reads the routine's block from the page's guide (How-to-use-<page>.md) when the guide holds it, the way runbook_link in skills/workflow-docs/scripts/counting.py does, and from the page otherwise. It still fails when neither holds a Steps line that names a command or file; the plan's red-team checks it fails with the Steps line removed.
4. A new land row, category defect, link https://github.com/Charlie-org146/agent-workflow-template/issues/6071, runs `python3 dev/toy/matrix-smoke.py --only runbook` and requires both the toy's exit status 0 and its "PASS: runbook:" line. It is seen red on GitHub at a head that has the row and not the fix, and green at the fix head.
5. GitHub's checks pass at the fix head, quick-checks with docs.py check included. After merge, the matrix-smoke job in main's first regression.yml push run is green; if it is not, #6071 is reopened. Existing tests and rows stay as they are apart from the matrix-smoke.py runbook-step change named above.

## In this goal
- The runbook block in How-to-use-Health.md, the matrix-smoke.py runbook-step change, the new defect row and its levels line.

## Not in this goal
- Any edit to docs/wiki/Health.md, .loop/routines.tsv or skills/workflow-docs/scripts; any other change to tests, rows or known reds.

## Classes

- a test change: dev/toy/matrix-smoke.py's runbook step reads the guide, named for the console's rule-7 record; a new test row (defect, #6071) and its line in .loop/regression-relevel.tsv; the routine's runbook text moves into a guide page; the console checks the exact lines, and they go to the owner only if the console finds they change the Health page's meaning (C2304); one extra push and one dispatch for the seen-red step, each on top's GO.

## Rules every step keeps

- Seen-red step (C2296), each push and dispatch on operation-top's GO: (1) one extra push of a red head (the new row, without the fix) to this goal's own branch; (2) one dispatch of regression.yml on that branch with target set to the new row's id only; (3) `regression.py red <id> --off-platform --runner linux-ci --commit <red sha>`; (4) then the fix push. The PR notes name every extra push and dispatch.
- Rule 1: the new row's category is defect and its link is the full https issue URL; the PR body says "Fixes #6071".
- Rule 2: the new row requires the toy's exit status 0 as well as its printed line: the output is captured first (`out=$(...) && printf '%s\n' "$out" | grep -q ...`), never only `| tail -1 | grep`.
- Rule 3: every Touches line is in the committed goal file before the first push.
- Proof is GitHub's checks at the exact head, and the one dispatch above. Nothing runs locally (C2268).
- ETA history for the plan's step ETAs: a regression.yml dispatch took 20 to 24 min (11 of the last 12 dispatches, 2026-11-23); a regression-pr run took 24 to 27 min (52 min at most, last 12 runs).

## PR notes (the worker writes and commits this section in the goal file before the fix push)

- Fixes #6071 (https://github.com/Charlie-org146/agent-workflow-template/issues/6071).
- Red head R: b4a63992fd36c80497dd20539b6cd59f27fbd300 (the row health-round-runbook-guide and its relevel line). Its one extra push and its one dispatch of regression.yml (target health-round-runbook-guide) were run by operation-mac; the dispatch run id is 47458765003. The red record line: "SEEN RED health-round-runbook-guide on 2026-12-05 (proved on linux-ci at b4a63992f)". Commit RR: e1f2ab457b0b0462b2399d632a43c79daaf4c608. The fix head's sha, the PR's checks at it and the board.py note exist only after the fix push and go in the PR body.
- LEVEL line from the tool, word for word: "LEVEL health-round-runbook-guide L1, risk none (src:17cd95f12b)". The row's goal cell is fix-6071-runbook:1 (console C2344).
- Test and row changes by name: the matrix-smoke.py runbook step (F3, commit 15bc91db59b407d385e50891a9cdaa8c40ecb9c6) now reads the guide first and fails when the chosen block has no Steps line, with four cases (guide-has-steps; guide-no-steps-page-has-steps, which passes only because the check failed; guide-lacks-block-page-has-steps; neither-has-steps); the row health-round-runbook-guide, its relevel line and the pending mark; the guide block in docs/wiki/How-to-use-Health.md (F1, d473b4da57e8e5656682394a16b254363feacd8f, byte copy of dev/toy/fixtures/Health.md lines 18 to 25, sha256 104da4321f753635b265d15e96871472af3f3c4810116a513e59df840103f35b); the render (F2, 55ecf8feb4e51c0793616e72b6106dcaf22f9c98).
- The render, `python3 skills/workflow-docs/scripts/render.py blocks`, printed four WROTE lines: README.md, docs/wiki/Home.md and docs/wiki/Principles.md (figures AUT-5,DEL-1,DEL-26,DOC-25,REG-4 block each), and docs/wiki/How-to-use-Automation.md (automation block). The Automation diff is the one link, Health#health-round to How-to-use-Health#health-round. The figures moved (for example README 97% (36/49) to 100% (37/50)) because of the new row and its seen red; top ruled (a): all four files are committed as F2. The render's reads were read-only; no wiki or docs publish ran (C2743).
- The quick-checks gate: merge-base 94026a662835af3f08d448ac9e85d7dc0721ffeb, quick-checks run 47277062245, conclusion success. The plan's text naming acc0588653d1 as the base is stale.
- The rows runbook-registry and automation-links-runbook: result in the PR's checks at the fix head (not known at commit time).
- The rows not run here (route A): the PR's checks at the fix head carry them; nothing was run locally.
- Refusal lines from tools: none.
- Rule-7 record (C2339 (b)): "matrix-smoke.py's runbook step also reads the page's guide, and still fails with no Steps line. New defect row #6071 and its relevel line. APPROVED, a test change, not a loosening." It stands only if the diff matches the frozen lines.
- Gap 6 correction: the plan said no figure changes; the figures counts did move, because of the new row and its seen red (README 36/49 to 37/50, and the other four rows in README, Home and Principles).
- Gap 10 correction: the RR diff of .loop/regression-red.tsv did drop one blank line (the file's first line) and add the final newline, besides the one appended row; the plan's sentence that origin/main's file has no blank line was wrong.
- Gap list: the PR body carries the "## Gap list" section before any merge ask, with the gaps of the plan, the two corrections above, and the red-team gap lines held for the PR notes.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

1. Open docs/wiki/How-to-use-Health.md at the fix head, section "## Runbooks". Expect: a "### health-round" block with the seven fields, byte for byte as dev/toy/fixtures/Health.md lines 18 to 25.
2. Run `git diff origin/main -- docs/wiki/Health.md .loop/routines.tsv` on the fix head. Expect: no output.
3. Open the dispatch run the PR notes name for the red head. Expect: the new row failed.
4. Open the new row in the PR's checks at the fix head. Expect: it passed.
5. After merge, open main's first regression.yml push run. Expect: the matrix-smoke job is green.
