# The v1.1.0 release brief becomes revision 5, word for word as the owner approved it apart from its last line, which records the approval (C2271, C2306)

- Slug: v110-release-brief-r5-3
- Review: one
- Touches: docs/release-brief-1.1.0.md
- Searched: none needed; a text goal, no tool built.
- ETA: 240 active minutes (estimate 191m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. docs/release-brief-1.1.0.md equals the approved revision 5 (sha256 e310e55f339a85c9088b2b1b55fd82571350a2da9f2cfb0a50fcf0cae3e5ac23) with exactly one change: its last line reads "Revision 5, approved by the owner on 2026-12-03." It is checked on the branch before any push. No other file changes apart from this file and the goal's own files.
2. GitHub's checks pass at this goal's head, including every row whose toy reads docs, the wiki or PRD lines (#5278). The PR names any such row the affected-test choice leaves out.

## Verify by hand

1. Compare docs/release-brief-1.1.0.md at the PR head with the approved revision 5 (sha256 e310e55f339a85c9088b2b1b55fd82571350a2da9f2cfb0a50fcf0cae3e5ac23). Expect: docs/release-brief-1.1.0.md equals the approved revision 5 apart from its last line, which reads "Revision 5, approved by the owner on 2026-12-03."
2. Open docs/release-brief-v1.1.0.md at the PR head. Expect: docs/release-brief-v1.1.0.md is unchanged from main.

## PR notes

<!-- The plan's PR-notes step fills this before the push. -->

- The brief's last line "Revision 5, approved by the owner on 2026-12-03." is the agent's PROPOSED line (DOC-2, C2377); the owner's approving review on the PR (RLS-2) is the owner's word that makes it the text. A different owner line stops this goal and a new goal carries it.
- Known now for the Gap list: CI_LOCAL_MISSING (the 12 local-only rows cannot be run by hand, C2268; an owner pending with three choices: run them once on the Mac in a scratch folder, merge without them, or move them to GitHub first); the release value is "leave" (no tag, no release); the nineteen docs-reading rule-2 rows (a subset of about 628 rows with the same pattern) that check a toy's printed lines with no exit check (narrow-root-172, repo-narrow-178, deployments-counts-pages, readme-commands-in-command-map, grd5-health-close, hlt2-twelve-groups, runbook-registry, prd-repo-green, lanes-headers, deploy-section-optional, pull-ff-only-passes, runbook-good, pods-size, make-room-3-package, make-room-b-3-package, settings-write-reference, one-way-to-run, publish-tables-regen, cut-fails-checks); the two non-KNOWN tree-once rows that fail plainly on a timeout (narrow-root-172, one-way-to-run); the five known rows with no open issue (lanes-headers, prd-repo-green, reg2-wording, cut-fails-checks, publish-tables-regen); the hand merge is outside merge.py and the merge queue and GitHub requires only quick-checks, so regression-pr gates nothing at merge (GRD-6). The route A record ids are C2382 and C2391.
- Gap list (C2329): the PR body carries a "## Gap list" section before any merge ask. It lists every gap between the diff and the pages the change touches, or says "No gaps". A safety or privacy gap stops the merge and goes to operation-top at once.
