# Plan: green-settings-docs

Files: dev/toy/test-settings-table.sh, skills/loop-files.md
Lines: 60
Gates: none
Classes: none

## Scope
Make three rows pass on main: settings-default-row and settings-overridden (both run dev/toy/test-settings-table.sh) and settings-reference-fresh (the Settings reference block in skills/loop-files.md must equal settings.py reference). Each was run on today's main first and fails. No setting's value changes, no row is loosened, deleted, waived, moved or given a longer limit, and no regression row is added.

## Why they are red
1. The toy runs setup.py with a throwaway home and no private-name list, so setup refuses and the setup branch never merges. The toy exports LOOP_PRIVATE_NAMES as an explicit empty list, as dev/toy/test-autorelease.sh does.
2. The default of base is now production and promote_after_goals (5) is a new setting, both from the merged task 16 change (#5966). The toy keeps base=main in its config, so two settings read as overridden, and the default-row check looks for main. The reference block and the Home and README settings blocks predate the change.

## Steps
1. dev/toy/test-settings-table.sh: export LOOP_PRIVATE_NAMES=/dev/null near the other exports (toy only). Remove base from the kept-keys filter in the python line that rebuilds the toy config (the tuple that keeps base, wiki_dir, criteria and version_file), so base sits at its default and the comment "every other setting at its default" stays true. Change the expected default in the default-row check from main to production. Both checks stay exact: exactly one overridden setting (parallel), and an exact default row for base with the word default. Neither is removed or widened. promote_after_goals was never kept by the filter, so it is not a cause.
2. skills/loop-files.md: its Settings reference tail (from the heading Settings reference to the end of the file) is replaced by the stdout of settings.py reference, spliced by a script, never typed: everything before the heading is kept byte for byte. settings.py reference --write is not used because it writes to a references folder that does not exist in this tree. The stale text is wider than base and promote_after_goals (several meanings were reworded), and the whole tail is regenerated. Before and after, the setting names and default values in that tail are compared with the code's settings table; no value changes, only the new default of base and the new setting.
3. docs/wiki/Home.md and README.md hold no settings block in this tree (the toy builds its own pages), so nothing is regenerated there and neither file changes; they stay in Touches only because the goal declared them. Done line 2 is met for the blocks that exist.
4. Seen red first: the three rows were run on main before any edit and fail; the commands and failing lines are in the build reply. After the edits each is run alone in an isolated clone with its own HOME and git, then the full suite runs on GitHub at the pull request, which also gives the package and suite line (done line 4).
5. Known and out of scope: the toy case README settings also fails (the README lacks the block); no row greps that line; it stays.

## Out of scope
Any setting's value or default, any other toy, any row, the settings code.

## Risks
The toy may need other expectations moved off main once base is at its default; any such change moves a literal to the new default and adds or loosens no check. Review reads the diff for this.
