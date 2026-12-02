# email_model.py and page_send.py get the standard no-prompt guard (DEL-10)

- Slug: v110-del10-guards
- Review: one
- Touches: skills/workflow-monitoring/scripts/email_model.py, skills/workflow-monitoring/scripts/page_send.py
- ETA: 265 active minutes (estimate 209m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. skills/workflow-monitoring/scripts/email_model.py and skills/workflow-monitoring/scripts/page_send.py each carry the same no-prompt guard block as workflow-health/scripts/issues.py (os.environ.update with GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true"), and each one's subprocess.run call reads stdin from DEVNULL. Nothing else in either file changes.
2. The rows scripts-no-hang and home-guard-catches-leak are shown green with that change, and red on 00a06a491 (main CI run 46798406592, jobs 143180379258 and 143180379143).
3. The docs and test checks pass, and existing tests and rows stay as they are.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->
