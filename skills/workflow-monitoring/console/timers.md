# The console's four routines

Each is a scheduled prompt in the console session: "run this routine exactly as written". Each run appends one line to the timer log ({log}): `YYYY-MM-DD HH:MM <routine>: <result>`. A run with nothing to report writes one line and wakes nobody.

## gate check | cron 1-59/15 * * * *
Run `python3 skills/workflow-monitoring/scripts/console.py rules` and compare its lines with the last run's, kept in {records}. For a rule that newly turned to a cross, tell the operation session once in one line naming the rule and the goal. Write `gate check: clean` when nothing changed.

## red team | cron 43 * * * *
Start a fresh reader (not the console) on the operation's decisions since the last pass, with no network. Record its findings in {records}. Write `red team: <n> findings`.

## status nudge | cron 19 * * * *
Ask each machine session for a one-line status. Write `status nudge: sent`.

## check-in | cron 4,34 * * * *
Print the check-in: the headline, All sessions, the Rules section (the six lines from the rule check, plus the console's own T1 and A1), Dependencies, Needs you and Coming up. The reply hook blocks a check-in that leaves a rule out. Write `check-in: sent`.
