# Plan: hourly-del10-guard

Files: skills/workflow-monitoring/scripts/hourly.py
Lines: 1
Gates: none
Classes: none

## Scope
One line in skills/workflow-monitoring/scripts/hourly.py: the DEL-10 process guard, the same line the sibling scripts carry. No other line of hourly.py, no toy, no row, no setting, no mail sent, no secrets. Touches allows hourly.py, dev/toy and .loop/regression.tsv; this plan changes only the first.

## Steps
1. Red first. In a git worktree add copy of main's content (this worktree's head a3e6cc780) with its own HOME and LOOP_PRIVATE_NAMES=/dev/null, run `bash dev/toy/test-rows.sh DEL-10` and capture the failing line ("hourly.py starts processes without the guard"), and run the row no-done-line-refused through `python3 skills/workflow-regression/scripts/regression.py run --ids no-done-line-refused` (read only the result line). Both red.
2. The fix. Add, right after `import sys` (line 7), exactly: `os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")  # no prompt ever blocks (DEL-10)`. Check hourly.py stays under its size cap (13,181 B now).
3. Green. In a fresh throwaway worktree of the fixed commit, with its own HOME, run the same DEL-10 case and the row no-done-line-refused: both pass. Also run the other cases of that row's command (DEL-1, DEL-2, DEL-4-verify).
4. Check done lines 1 and 2 from those runs; done line 3 is the delivery lane's own result for the final head (a partial lane run is called partial).
5. Diff check: `git diff --name-only $(git merge-base origin/main HEAD)..HEAD` lists only hourly.py and this goal's two files; `git status --porcelain` clean. No hand-written record; no history rewrite.

## Out of scope
Any other file or guard in hourly.py or elsewhere; changing the DEL-10 check or the row; mail.
