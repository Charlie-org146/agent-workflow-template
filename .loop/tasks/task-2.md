# The spec is in

- Feature: task 2
- Release: v1.1.0
- Goals: v110-spec-in-2
- Needs: 
- Replaced by: 
- Source: owner o1081
- Record: o1081, the owner's approval of task 2's six done lines (no page-file sha exists)
- Lines v110-spec-in-2: ["1. Each of the 34 approved pages is one docs/wiki source file with its requirement text unchanged: the 5 principle 1 pages from guided-features-redraft-7-DRAFT-2026-11-25.md (approved 11-24, with PRIN-3 and PRIN-7 as approved in o1001) and the 29 pages for principles 2 to 9 from aspect-features-redraft-3-2026-11-25.md (principles 2 to 8 approved 11-24; principle 9, Decisions, RED-6 and RED-7 approved in o1001); the docs check counts 34 and finds every new ID once.", "2. Each page has FEAT-1's sections in order and sits under exactly one principle, with at most 5 features per principle; a toy page with a section out of order fails the docs check.", "3. Every old ID in the two \"where it came from\" tables resolves to its new ID, and every old page in docs/wiki is a pointer page that names its new IDs and holds no requirement text of its own.", "4. Every row in .loop/regression.tsv keeps a link to a live requirement ID, and a toy row linked to an unknown or retired ID fails the check.", "5. A merge to main no longer creates a tag or a GitHub release: release.yml no longer runs on push to main, and a toy merge leaves the tag count unchanged.", "6. A release whose next version already exists as a tag is refused."]
- Safety items: 

## Purpose

Task 2's approval record: the owner's approval of task 2's six done lines (o1081). No page file with a sha exists, so this file has no Page line: no start opens on it, and a start under it stays typed.

## Done when

Goal v110-spec-in-2:

- 1. Each of the 34 approved pages is one docs/wiki source file with its requirement text unchanged: the 5 principle 1 pages from guided-features-redraft-7-DRAFT-2026-11-25.md (approved 11-24, with PRIN-3 and PRIN-7 as approved in o1001) and the 29 pages for principles 2 to 9 from aspect-features-redraft-3-2026-11-25.md (principles 2 to 8 approved 11-24; principle 9, Decisions, RED-6 and RED-7 approved in o1001); the docs check counts 34 and finds every new ID once.
- 2. Each page has FEAT-1's sections in order and sits under exactly one principle, with at most 5 features per principle; a toy page with a section out of order fails the docs check.
- 3. Every old ID in the two "where it came from" tables resolves to its new ID, and every old page in docs/wiki is a pointer page that names its new IDs and holds no requirement text of its own.
- 4. Every row in .loop/regression.tsv keeps a link to a live requirement ID, and a toy row linked to an unknown or retired ID fails the check.
- 5. A merge to main no longer creates a tag or a GitHub release: release.yml no longer runs on push to main, and a toy merge leaves the tag count unchanged.
- 6. A release whose next version already exists as a tag is refused.
