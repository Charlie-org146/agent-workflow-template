# The owner can see and control what needs them: one table on the HUMAN page says, for every kind of thing the loop produces, who writes it, who can change it and what enforces that; every requirement has an acceptance case whose exact text only the owner approves; the loop cannot change an approved case; and each test names the case it carries out.

- Slug: v140-human-involvement
- Review: one
- Touches: docs/wiki/spec-HUMAN.md, skills/workflow-docs/scripts/human.py, dev/toy/test-human.sh, .loop/docs.tsv, .loop/regression.tsv
- ETA: 875 active minutes (estimate 700m plus a 25% margin, rough)
- Searched: At origin/main 19f418f44. Source: the console draft feature-draft-human-involvement.md (Draft 1, 2026-12-09, sha c585806b), from the owner words of 2026-12-08 23:58 and 2026-12-09 00:05; its 19 acceptance cases are DRAFT until the owner approves their exact text, the build writes tests for them as they stand, and a case the owner later changes changes its test. Adopted, not rebuilt: the Features layout and its sections (FEAT-1), the docs check (docs.py) and quick checks, the Principle line that lists a page under Guided, regression.tsv rows and their seen_red. New: the who-writes table as one data file shown on the page, the acceptance-case store, the approval record and its one writer, the case-to-test check and the three counts. docs.py is 20,226 bytes and criteria.py 19,972, both near the 20,480-byte cap, so new code goes in a new module (human.py) with a call or two paid for by their own comments. Design questions for the idea step: where the table and the cases live; what the approval record is and what writes it; how it holds until the GitHub App exists (owner item 3a). One writer per file: T1 (v130-local-fallback-run) owns board_status.py, config.json, START.md and settings.py; T2 (v130-rules-as-requirements) owns health.py, rulebook.py and Rules.md; v140-release-backlog-adoption owns release.py, cutcheck.py, sync.py, update.py, pin.py, backlog.md and the Release and Adoption pages; this goal edits none of them. .loop/docs.tsv and .loop/regression.tsv are shared by python3 -I appends only; any other shared file (docs.py, criteria.py, Principles.md, the status check) is a PENDING for the console.

## Done lines

Frozen. A wrong done line needs a new goal.

1. HUMAN-1: Every kind of thing the loop produces has one row in the table on the HUMAN page: who writes it, who can change it, and what enforces that. A kind of file with no row fails the docs check.
2. HUMAN-2: Every requirement, functional or non-functional, has at least one acceptance case: given, when, then, with its expected result. The owner writes each case or approves the AI draft, and only the owner approving its exact text makes it approved.
3. HUMAN-3: The loop cannot change or remove an approved case. A pull request that alters the text of an approved case fails the quick checks until the owner approves the new text.
4. HUMAN-4: The AI writes the test code, and each test names the case it carries out. A test whose expected result differs from its approved case fails. A case with no test, or with a test never seen failing, shows as not enforced.
5. HUMAN-5: A requirement that no script can check names how it is checked: by tool, by script, or by the owner. One checked by the owner shows the date the owner last checked it. A requirement with no check never shows as met.
6. HUMAN-6: Every status check and every feature page shows, for each feature, how many requirements have an approved case with a proven test, an approved case only, and neither.
7. HUMAN-7: What the owner has to read stays small. A case is at most 40 words, and cases wait for the owner in one list ordered by harm: privacy, safety and merges first. A new or changed requirement merges only with an approved case; older ones show as not checked until the owner reaches them.
8. HUMAN-8: The record of what the owner approved cannot be written by a worker. Only the approval step writes it, and a pull request that edits it by hand fails the quick checks.
9. The page spec-HUMAN.md is in the Features layout, listed under Guided, with its requirement text and every acceptance case approved by the owner before anything merges; the pull request stays a draft until then.
10. Each done line has its own test row, seen failing on GitHub, each test naming the acceptance case it carries out; and the standard package line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
