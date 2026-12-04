# Codex workers: one new feature page (CDX) under principle 4 Cheap, text only

- Slug: v110-codex-workers-text
- Review: one
- Touches: docs/wiki/spec-CDX.md, skills/workflow-docs/scripts/spec_data.tsv, docs/wiki/Home.md, README.md, .loop/system-map.tsv, docs/wiki/Viewer.md, docs/wiki/Viewer.html, docs/wiki/system-design-by-principle.svg, docs/wiki/system-design-by-feature.svg, .loop/kept/v110-codex-workers-text.tsv
- ETA: 335 active minutes (estimate 265m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. docs/wiki/spec-CDX.md exists with exactly the text above, from "# Codex workers:" through the Revisions list.
2. No other requirement's words, numbering or status change anywhere.
3. The docs check passes, the pages it regenerates follow, and existing tests and rows stay as they are.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

1. Run `shasum -a 256 docs/wiki/spec-CDX.md`.
   Expect: it prints db75db5d05069865c2971f1fc562983e185d7b52a4b58acf37a1380d73e964c9.
2. Open docs/wiki/spec-CDX.md and read it against the approved draft, from "# Codex workers:" to the Revisions list.
   Expect: the words are the same, with six requirements CDX-1 to CDX-6 under principle 4 Cheap.
3. Run `python3 skills/workflow-docs/scripts/docs.py check`.
   Expect: it prints DOCS OK.
4. Run `git diff origin/main --name-only`.
   Expect: only the wiki page, its registry rows, Home, README, the system map, Viewer and the two diagrams, and the goal and plan files; no script, toy, regression row or .loop/config.json.

## PR notes

- Text only: one new feature page, docs/wiki/spec-CDX.md (CDX-1 to CDX-6, principle 4 Cheap), copied byte for byte from the approved draft (sha256 db75db5d05069865c2971f1fc562983e185d7b52a4b58acf37a1380d73e964c9), with its registry rows, the Home and README requirement tables, two system-map boxes and the regenerated Viewer and diagrams.
- No other requirement's words, numbering or status changed. No code, toy, regression row or .loop/config.json change; the build of the Codex workers arrives in a later goal.
- The Revisions line is the approved page's own and is kept exactly as written.
- How-to-use-Documentation and Principles show as stale only because this branch committed; both are stamped kept through the kept file, with no page text changed.
- Merges after the Fit and principle1 goals (README and Home overlap); a conflict there is regenerated, not hand-merged.
