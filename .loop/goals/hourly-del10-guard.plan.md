# Plan: hourly-del10-guard

Files: skills/workflow-monitoring/scripts/hourly.py, skills/workflow-monitoring/scripts/page.py, skills/workflow-monitoring/scripts/page_text.py
Lines: 3
Gates: none
Classes: none

## Scope
One line in each of the three scripts under skills/workflow-monitoring/scripts that use subprocess and carry no DEL-10 guard: hourly.py, page.py and page_text.py (the DEL-10 case scans every skills/*/scripts/*.py and refuses the first without GIT_TERMINAL_PROMPT, so all three are needed; operation-mac widened Touches to page.py and page_text.py). The same line in each, right after the imports like the siblings, kept short for the size cap and to avoid conflicts with #6015 and email-templates, which also edit page.py and page_text.py: `os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")` (119 B with its newline; the siblings' trailing comment is left off to save bytes). No other change to those files, no toy, no row, no setting, no mail sent, no secrets.

## Steps
1. Red first. In a git worktree add copy of main's content (this worktree's base) with its own HOME and LOOP_PRIVATE_NAMES=/dev/null, run `bash dev/toy/test-rows.sh DEL-10`; capture the failing line (the first offender, hourly.py, then page.py, then page_text.py as each is fixed) and run the row `no-done-line-refused` through `python3 skills/workflow-regression/scripts/regression.py run --ids no-done-line-refused` (read only the result line). Both red.
2. The fix, one commit per file: add the line above after the last import of hourly.py (after `import sys`, line 7), of page.py (after `import time`, before `HERE = ...`, so after the stdlib imports) and of page_text.py (after `import time`). Size check: dev/toy/test-email-hourly.py:355 requires each of hourly.py, page.py, page_text.py, notify.py and mailbox.py to be at most 20,480 B. Measured on this base: hourly.py 13,181 B, page.py 20,022 B, page_text.py 6,922 B; page.py is 20,343 B on #6015's branch, so +119 B gives 20,462 B there, still under the cap.
3. Green. In a fresh throwaway worktree of the fixed commit, with its own HOME, run the same DEL-10 case and the row no-done-line-refused: both pass; also run the row's other cases (DEL-1, DEL-2, DEL-4-verify) and `python3 dev/toy/test-email-hourly.py` (its size check and the hourly tests).
4. Check done lines 1 and 2 from those runs; done line 3 is the delivery lane's own result for the final head (a partial lane run is called partial).
5. Diff check: `git diff --name-only $(git merge-base origin/main HEAD)..HEAD` lists only the three scripts and this goal's two files; each script's diff is one added line; `git status --porcelain` clean. No hand-written record; no history rewrite; no fetch.

## Out of scope
Any other file or guard; changing the DEL-10 check or the row; mail; merging with #6015 or email-templates (the conflict risk is kept low by the one-line change).
