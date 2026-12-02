# email_model.py and page_send.py get the standard no-prompt guard (DEL-10)

- Slug: v110-del10-guards
- Review: one
- Touches: skills/workflow-monitoring/scripts/email_model.py, skills/workflow-monitoring/scripts/page_send.py, .loop/kept/v110-del10-guards.tsv
- ETA: 265 active minutes (estimate 209m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. skills/workflow-monitoring/scripts/email_model.py and skills/workflow-monitoring/scripts/page_send.py each carry the same no-prompt guard block as workflow-health/scripts/issues.py (os.environ.update with GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GIT_EDITOR="true", GIT_ASKPASS="true", SSH_ASKPASS="true"), and each one's subprocess.run call reads stdin from DEVNULL. Nothing else in either file changes.
2. The rows scripts-no-hang and home-guard-catches-leak are shown green with that change, and red on 00a06a491 (main CI run 46798406592, jobs 143180379258 and 143180379143).
3. The docs and test checks pass, and existing tests and rows stay as they are.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Verify by hand

1. Run `grep -c GIT_TERMINAL_PROMPT skills/workflow-monitoring/scripts/email_model.py skills/workflow-monitoring/scripts/page_send.py`.
   Expect: each file prints 1.
2. Run `bash dev/toy/test-rows.sh DEL-10`.
   Expect: it prints PASS DEL-10.
3. Run `python3 skills/workflow-docs/scripts/docs.py check`.
   Expect: it prints DOCS OK.

## PR notes

- Two files only: each gets the same no-prompt guard block as workflow-health/scripts/issues.py after its imports, and its one subprocess.run call reads stdin from DEVNULL. No toy, row or other file changed.
- Exactly these two scripts lacked the guard: a scan of skills/*/scripts/*.py for subprocess use without GIT_TERMINAL_PROMPT lists only them.
- Red on 00a06a491 (a throwaway checkout, the rows run through the regression tool's own environment, no store variable): scripts-no-hang fails with "FAIL DEL-10: email_model.py starts processes without the guard" and "no-hang: a script can prompt"; home-guard-catches-leak fails with the same DEL-10 line. The DEL-10 loop stops at its first miss, so it names only email_model.py.
- Green on this branch: both rows pass (rc 0), and test-email-page.py and test-email-templates.py print ALL PASS.
- regression-runs.tsv took main's version at the take-in; #6050's rows were re-recorded by pr
