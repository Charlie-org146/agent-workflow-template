# Plan: green-settings-docs

Files: dev/toy/test-settings-table.sh, skills/loop-files.md, docs/wiki/Home.md, README.md
Lines: 60
Gates: none
Classes: none

## Scope
Make three rows pass on main: settings-default-row and settings-overridden (both run dev/toy/test-settings-table.sh) and settings-reference-fresh (the Settings reference block in skills/loop-files.md must equal settings.py reference). Each was run on today's main first and fails. No setting's value changes, no row is loosened, deleted, waived, moved or given a longer limit, and no regression row is added.

## Why they are red
1. The toy runs setup.py with a throwaway home and no private-name list, so setup refuses and the setup branch never merges. The toy exports LOOP_PRIVATE_NAMES as an explicit empty list, as dev/toy/test-autorelease.sh does.
2. The default of base is now production and promote_after_goals (5) is a new setting, both from the merged task 16 change (#5966). The toy keeps base=main in its config, so two settings read as overridden, and the default-row check looks for main. The reference block and the Home and README settings blocks predate the change.

## Steps
1. dev/toy/test-settings-table.sh: export LOOP_PRIVATE_NAMES=/dev/null near the other exports (toy only). Stop keeping base in the toy config, so it sits at its default. Change the expected default in the default-row check from main to production. Both checks stay exact: exactly one overridden setting (parallel), and an exact default row for base with the word default. Neither is removed or widened.
2. Regenerate the blocks only by the tools: settings.py reference --write for skills/loop-files.md, and the docs render for the Settings blocks on Home and in the README. No value is typed by hand.
3. Seen red first: the three rows were run on main before any edit and fail (recorded in the idea reply). After the edits each is run alone, then the full suite on GitHub at the pull request.
4. Every command that runs a toy or setup uses a throwaway HOME and, in a toy only, LOOP_PRIVATE_NAMES=/dev/null. Nothing runs with the real home.

## Out of scope
Any setting's value or default, any other toy, any row, the settings code.

## Risks
The toy may need other expectations moved off main once base is at its default; any such change moves a literal to the new default and adds or loosens no check. Review reads the diff for this.
