# Task 2 of v1.1.0, The spec is in (owner o1081; done line 6 per o1089; prefix renames per o1087): the 34 approved pages become the repo's spec in docs/wiki by their new IDs, with the stale draft and not-approved marks dropped; old pages point at the new IDs; test rows keep their links (slug links accepted for now); only the per-merge release is turned off and auto_merge stays on. Approvals given after 11-24 on old IDs are spec-change items, not this goal.

- Slug: v110-spec-in-2
- Review: one
- Touches: docs/wiki, skills/workflow-docs, skills/workflow-release, .github/workflows/release.yml, dev/toy, .loop/regression.tsv, README.md
- ETA: 1020 active minutes (estimate 813m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. Each of the 34 approved pages is one docs/wiki source file with its requirement text unchanged: the 5 principle 1 pages from guided-features-redraft-7-DRAFT-2026-11-25.md (approved 11-24, with PRIN-3 and PRIN-7 as approved in o1001) and the 29 pages for principles 2 to 9 from aspect-features-redraft-3-2026-11-25.md (principles 2 to 8 approved 11-24; principle 9, Decisions, RED-6 and RED-7 approved in o1001); the docs check counts 34 and finds every new ID once.
2. Each page has FEAT-1's sections in order and sits under exactly one principle, with at most 5 features per principle; a toy page with a section out of order fails the docs check.
3. Every old ID in the two "where it came from" tables resolves to its new ID, and every old page in docs/wiki is a pointer page that names its new IDs and holds no requirement text of its own.
4. Every row in .loop/regression.tsv keeps a link to a live requirement ID, and a toy row linked to an unknown or retired ID fails the check.
5. A merge to main no longer creates a tag or a GitHub release: release.yml no longer runs on push to main, and a toy merge leaves the tag count unchanged.
6. A release whose next version already exists as a tag is refused.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## PR notes
- Excluded text: the Decisions page's 11th section "Where each requirement came from" (aspect source lines 2322 to 2329, five bullets quoting the owner's words on DCID-1 to DCID-8) is not on spec-DCID.md. It is an `excluded` row in spec_data.tsv with its line range and sha; the text stays in the source file (top, TD2426, DOC-2; same as the Findings table).
- Principles.md stays as the front door, unchanged (owner o1108); a later goal moves the front door to spec-PRIN.md. Its tables show the old IDs until then.
- Check loosening 1 (TD2434 B1; changed-assertion rule TD162/BI-18): `docs.py check` no longer reports DOC-19 LINKS (a link outside this repo) for the 34 spec-*.md pages. It still reports LINKS on every other page. Why: the approved text carries 18 source links (code.claude.com, json-schema.org and others) and must stay unchanged. Scope is tested in dev/toy/test-spec.py (spec.quiet).
- Check loosening 2 (TD2434 B2): `docs.py check` no longer reports the routines.tsv FORMAT finding "a routine on a feature page" (DOC-16) for a routine whose page is now a pointer page (health-round on Health). It still reports it for every other routine. Why: the runbook stays in the unchanged guide, and deployments.howto keys routines on feature pages, which a pointer page is not; pointing it at the spec page is not possible there. Scope is tested in test-spec.py.
- Commit results for abe133035 to 602f651a8: notes folder v110-spec-in-2-commit-results.md (TD2437).
- DRAFT PENDING OWNER: the parent map for 11 old IDs (notes folder v110-spec-in-2-parent-map.md). No pr until the owner approves it.
- Check loosening 3 (TD2434 A; TD162/BI-18): Home's DOC-23 rule "a How-to link per feature" (pageformat.frontdoor) now also accepts a `####` heading whose own block links a `spec-*` page; before, only a `How-to-use-<heading>` link anywhere in the section passed. A heading with neither still fails. Why: the README and Home tables are grouped under the new spec pages, which have no guide. Scope is tested in dev/toy/test-spec.py (a heading with neither link fails; the original pageformat.py fails the spec-heading case).
