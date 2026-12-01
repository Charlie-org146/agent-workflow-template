# a read-only inventory of everything principle 6 enforces and what turning each part off exposes

- Slug: retire-p6-inventory
- Review: one
- Touches: not declared
- ETA: 405 active minutes (estimate 323m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. A page lists every check, hook, CI step, ruleset, GitHub setting, regression row, record path and goal that enforces SCAN, SAFE, GUARD or ACCS, each with its file and line or setting name.
2. Each entry says plainly what turning it off exposes in practice, and which running or queued goals depend on it.
3. It is read-only: no code, setting, row, hook, ruleset or page outside the new inventory page changes, and the private-name check passes on that page.
4. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

Starting list, verbatim from the owner-approved page (C894):

## What enforces it (first look; goal 1 lists every line)
- Code: skills/workflow-delivery/scripts/private.py (the scan and the commit/push hook), safety_scan.py (the safety-class scan behind every goal's start items, findings and "a test loosened or deleted"), guards.py (guard checks), monitoring govern_hook.py and reply_hook.py; the health guard reads.
- Toys and rows: about 30 regression rows run those scripts directly (test-private-checks, test-guards, test-guard-enforce, test-dlf-scan, test-goal and others), plus about 109 rows that mention private, leak, safety or guard.
- CI and GitHub: the regression workflows rerun the hooks' checks (GUARD-3); the main and production rulesets; secret scanning and push protection; workflow permissions blocks.
- Records: the start-item review, ruled closes ("APPROVES ... file" tokens), the console's C-records and the owner-only safety approvals all key off the safety classes.

## What retiring each exposes, in practice
- SCAN: nothing stops a private name, home path, mail address or key from being committed, pushed, posted in a PR or issue, or mailed. The template is PUBLIC, and its goals routinely touch downstream material (today alone: a downstream repo name in a goal line, a downstream goal and file names in a local commit, a public page name in pictures). With the scan gone, those reach GitHub.
- SAFE: goals stop waiting for you on deletions that can't be undone, money, security settings, private data, merges, promise changes and loosened tests. Workers and the console would act on these without your word.
- GUARD: direct and force pushes to main and production become possible, a hook can be skipped with nothing catching it, and nobody checks that guards are on.
- ACCS: automation may run with your own identity and broad tokens, a worker may touch other goals' branches, and things may be written outside without your say.

## Goals already running or queued that depend on it
- owner-pending-never-auto-2 and v110-plan-ahead-owner-2 (both exist to keep SAFETY and owner questions from being auto-approved).
- template-pictures (BR-SCAN-WIDE and BR-REAL-LIST, C868; item 306).
- email-page (#6012) and email-hourly (the private-name hold on every mail; recipient fixed).
- row-approval-names-change (#6011, uses the "a test loosened or deleted" class).
- Every goal's start review and finding closes.
Each of these would need its own decision: keep its local check, or drop it.


Owner choices: 2 (finish in-flight goals first), 3 (renumber 7-9 to 6-8), 4 (after task 25 and the email goals); answer 1 is reconfirmed when goal 2's lines come.
