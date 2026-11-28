# Fix #5955 (merge blocker, no task; owner o1159): dev/toy/test-codex.sh's live part gives the toy HOME no flow.json, so its go step refuses ('no skill flow is set', flow.py:95) and codex-key-commands cannot pass live; the fix gives the toy HOME a flow.json or runs go with the built-in flow.

- Slug: v110-codex-toy-flow
- Review: one
- Touches: dev/toy/test-codex.sh
- ETA: 265 active minutes (estimate 210m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. test-codex.sh's live part gives its toy HOME a flow.json, or runs go with the built-in flow, so `goal.py new codex-toy --here ...` no longer refuses with 'no skill flow is set'; shown failing first on main ab24021ef through a run of the toy's go step with no Codex, then passing.
2. Given Codex is not on PATH, the toy's non-live cases pass as before and the live part still exits 77 (SKIPPED); no live Codex is used to prove this goal.
3. No other toy, row, skill or page changes; the diff against main is dev/toy/test-codex.sh only, plus the goal's own files and the tool's record and generated-table commits.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
