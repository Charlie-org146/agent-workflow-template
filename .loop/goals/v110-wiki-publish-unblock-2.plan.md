# Plan: v110-wiki-publish-unblock-2

Files: scripts/public-origins.json, skills/workflow-docs/scripts/docs.py, dev/toy/test-wiki-publish-quiet.py, .loop/regression.tsv, .loop/regression-relevel.tsv, .loop/regression-risk.tsv, dev/toy/approved-row-changes.tsv
Lines: 150
Gates: none
Classes: none

## Steps
1. scripts/public-origins.json: append exactly the 13 origins of done line 1, no other key or order change. Check: `docs.py audit --base "" --dry-run` on the tree shows 0 DOC-19 LINKS findings.
2. docs.py cmd_publish (line ~335): after `found` is built and before `if found:`, add `found = spec.quiet(root, found)`, the call docs.py check makes at line 293. spec is already imported there. wiki.py publish runs docs.py publish as a subprocess, so it needs no edit; wiki.quieted stays for wiki.pending. The cut gate, reviewer and release.docs_trouble are untouched.
3. Toy dev/toy/test-wiki-publish-quiet.py: explicit minimal env built from scratch (no store variable, no network, GIT_TERMINAL_PROMPT=0), a tiny repo in a temp dir with a pointer page and two routines.tsv rows for routines on it. Cases: (a) docs.py publish --dry-run no longer refuses on the two FORMAT lines; (b) release.docs_trouble still reports them; (c) a FORMAT line for a routine not on a pointer page still refuses publish. Red on main in a separate clone with its own FAIL line (case a), green after.
4. Row: regression.py add for the toy, then red --break proof run in a separate clone (TD3580); relevel/risk/approved-row-changes through the tool. Rule-7 diff of the toy and rows goes to the console inbox with sha256 before commit.
5. PR notes list every caller of docs.py publish: wiki.py publish (merge.py via wiki.cmd_publish), enforce.py MIG_WIKI_STALE fix text, workflow-docs SKILL.md and references/commands.md, toys test-wiki.sh, test-migration.sh, test-delivery-release.sh, test-wiki-images.sh, test-docs.sh, test-sysmap-logs.py. Run those toys for no change.

## Risk
A finding spec.quiet drops can no longer stop a publish. Its scope is only LINKS on spec pages and routines.tsv FORMAT on pointer-page routines, the same two docs.py check drops.

## Tests
The new toy plus the toys named in step 5, docs.py check and the test checks.
