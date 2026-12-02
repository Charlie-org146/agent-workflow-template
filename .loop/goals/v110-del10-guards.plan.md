# Plan: v110-del10-guards (revision 1)

Files: skills/workflow-monitoring/scripts/email_model.py, skills/workflow-monitoring/scripts/page_send.py
Lines: 6
Gates: none
Classes: none

## Steps
1. In email_model.py and in page_send.py, after the import block and before the first use, add `os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true")`, the block workflow-health/scripts/issues.py carries. Module level, not inside a function.
2. Give each file's one subprocess.run call `stdin=subprocess.DEVNULL` (email_model.py line 103, page_send.py line 61). Before editing page_send.py, check the script it launches ("one") reads no stdin. Nothing else in either file changes.
3. Proof: run the DEL-10 loop of dev/toy/test-rows.sh and the rows scripts-no-hang and home-guard-catches-leak in a throwaway worktree on 00a06a491 (red; record which file the loop names first) and with the change (green); keep the outputs for the PR notes with no absolute paths. Run test-email-hourly.py, test-email-structure.py and test-hourly-outcome.py once, and docs.py check.
4. Fill `## Verify by hand`.
Not in this goal: any toy, row or other file.
